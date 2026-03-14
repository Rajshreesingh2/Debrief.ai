"""
Hybrid retriever: dense (Qdrant vector) + sparse (BM25) fused via Reciprocal Rank Fusion.
Then reranked by cross-encoder before returning top-K.
"""

from qdrant_client import QdrantClient
from qdrant_client.models import SearchRequest
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
from app.core.config import settings
import numpy as np


class HybridRetriever:
    def __init__(self):
        self.qdrant = QdrantClient(host=settings.QDRANT_HOST, port=settings.QDRANT_PORT)
        self.reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
        self.collection = settings.QDRANT_COLLECTION_NAME

    def retrieve(
        self,
        query: str,
        query_embedding: list[float],
        corpus_docs: list[dict],
        top_k: int = 5,
        dense_k: int = 20,
        sparse_k: int = 20,
    ) -> list[dict]:
        """
        Full hybrid retrieval pipeline:
        1. Dense retrieval via Qdrant ANN
        2. Sparse retrieval via BM25
        3. Reciprocal Rank Fusion
        4. Cross-encoder reranking
        5. Return top_k
        """

        # 1. Dense retrieval
        dense_results = self._dense_retrieve(query_embedding, dense_k)

        # 2. Sparse retrieval
        sparse_results = self._sparse_retrieve(query, corpus_docs, sparse_k)

        # 3. Fuse with RRF
        fused = self._reciprocal_rank_fusion(dense_results, sparse_results, k=60)

        # 4. Rerank top-20 with cross-encoder
        top_candidates = fused[:20]
        reranked = self._rerank(query, top_candidates)

        return reranked[:top_k]

    def _dense_retrieve(self, query_embedding: list[float], k: int) -> list[dict]:
        results = self.qdrant.search(
            collection_name=self.collection,
            query_vector=query_embedding,
            limit=k,
            with_payload=True,
        )
        return [
            {"id": r.id, "score": r.score, "payload": r.payload}
            for r in results
        ]

    def _sparse_retrieve(self, query: str, corpus_docs: list[dict], k: int) -> list[dict]:
        tokenized_corpus = [doc["text"].lower().split() for doc in corpus_docs]
        bm25 = BM25Okapi(tokenized_corpus)
        tokenized_query = query.lower().split()
        scores = bm25.get_scores(tokenized_query)
        top_indices = np.argsort(scores)[::-1][:k]
        return [
            {"id": corpus_docs[i]["id"], "score": float(scores[i]), "payload": corpus_docs[i]}
            for i in top_indices
        ]

    def _reciprocal_rank_fusion(
        self,
        dense: list[dict],
        sparse: list[dict],
        k: int = 60,
    ) -> list[dict]:
        """
        RRF score = sum(1 / (k + rank)) across all result lists.
        Higher is better.
        """
        scores: dict[str, float] = {}
        all_docs: dict[str, dict] = {}

        for rank, doc in enumerate(dense):
            doc_id = str(doc["id"])
            scores[doc_id] = scores.get(doc_id, 0) + 1 / (k + rank + 1)
            all_docs[doc_id] = doc

        for rank, doc in enumerate(sparse):
            doc_id = str(doc["id"])
            scores[doc_id] = scores.get(doc_id, 0) + 1 / (k + rank + 1)
            all_docs[doc_id] = doc

        sorted_ids = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)
        return [
            {**all_docs[doc_id], "rrf_score": scores[doc_id]}
            for doc_id in sorted_ids
        ]

    def _rerank(self, query: str, candidates: list[dict]) -> list[dict]:
        """Cross-encoder reranking for precision."""
        if not candidates:
            return candidates

        pairs = [
            [query, c["payload"].get("text", c["payload"].get("processed_text", ""))]
            for c in candidates
        ]
        scores = self.reranker.predict(pairs)

        for doc, score in zip(candidates, scores):
            doc["rerank_score"] = float(score)

        return sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)
