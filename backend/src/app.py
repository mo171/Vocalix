from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.routes import (
    auth,
    onboarding,
    sessions,
    turns,
    workbench,
    reports,
    tasks,
    dashboard,
    payments,
    vapi_webhook,
    profile,
)
from src.lib.supabase import init_supabase
from src.lib.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──
    logger.info("Starting Vocalyx backend")
    init_supabase()
    logger.info("All connections established")
    yield
    # ── Shutdown ──
    logger.info("Vocalyx backend shut down cleanly")


app = FastAPI(
    title="Vocalyx API",
    version="1.0.0",
    description="AI-powered English fluency platform backend",
    lifespan=lifespan,
)

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://vocalyx.ai",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──
app.include_router(auth.router,