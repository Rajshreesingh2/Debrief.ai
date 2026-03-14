from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import init_db
from app.api.routes import incidents, clusters, query, teams, webhooks, alerts, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown logic."""
    await init_db()
    yield


app = FastAPI(
    title="DebriefAI API",
    description="Turns every failure into a living, searchable, proactive knowledge asset.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(health.router, tags=["health"])
app.include_router(incidents.router, prefix="/api/incidents", tags=["incidents"])
app.include_router(clusters.router, prefix="/api/clusters", tags=["clusters"])
app.include_router(query.router, prefix="/api/query", tags=["query"])
app.include_router(teams.router, prefix="/api/teams", tags=["teams"])
app.include_router(webhooks.router, prefix="/api/webhooks", tags=["webhooks"])
app.include_router(alerts.router, prefix="/api/alerts", tags=["alerts"])
