from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import inngest.fast_api
from dotenv import load_dotenv

from src.routes import (
    auth, onboarding, sessions, turns, workbench,
    reports, tasks, dashboard, vapi_webhook, profile, ielts,
    # payments,
)
from src.lib.supabase import init_supabase
from src.lib.inngest import inngest_client
from src.inngest_funtion import post_session_pipeline, xp_award_pipeline
from src.lib.logger import get_logger
from src.routes import vapi_llm
from src.services.scoring.backend_selector import (
    get_workbench_asr_provider,
    is_workbench_acoustic_fallback_enabled,
    is_workbench_strict_acoustic,
    get_pronunciation_backend,
    is_legacy_acoustic_enabled,
    should_preload_workbench_acoustic_model,
)
from src.services.scoring.acoustic_word_scorer import get_acoustic_model_name, warmup_acoustic_backend

logger = get_logger(__name__)

# Ensure backend-local env vars are loaded for dev and uvicorn reload workers.
load_dotenv(Path(__file__).resolve().parent.parent / ".env.local")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Vocalyx backend")
    init_supabase()
    if is_workbench_strict_acoustic() and should_preload_workbench_acoustic_model():
        warmup = warmup_acoustic_backend()
        logger.info(
            "Workbench acoustic backend warmup",
            extra={
                "ready": warmup.get("ready"),
                "acoustic_model": warmup.get("acoustic_model"),
                "load_ms": warmup.get("load_ms"),
                "error": warmup.get("error"),
            },
        )
    logger.info("All connections established")
    yield
    logger.info("Vocalyx backend shut down cleanly")


app = FastAPI(
    title="Vocalyx API",
    version="1.0.0",
    description="AI-powered English fluency platform backend",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://vocalyx.ai"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Inngest ──
inngest.fast_api.serve(
    app,
    inngest_client,
    [post_session_pipeline, xp_award_pipeline],
)

# ── Routers ──
app.include_router(auth.router,         prefix="/auth",       tags=["Auth"])
app.include_router(onboarding.router,   prefix="/onboarding", tags=["Onboarding"])
app.include_router(sessions.router,     prefix="/sessions",   tags=["Sessions"])
app.include_router(turns.router,        prefix="/turns",      tags=["Turns"])
app.include_router(workbench.router,    prefix="/workbench",  tags=["Workbench"])
app.include_router(reports.router,      prefix="/reports",    tags=["Reports"])
app.include_router(tasks.router,        prefix="/tasks",      tags=["Tasks"])
app.include_router(dashboard.router,    prefix="/dashboard",  tags=["Dashboard"])
app.include_router(ielts.router,        prefix="/ielts",      tags=["IELTS"])
# app.include_router(payments.router,     prefix="/payments",   tags=["Payments"])
app.include_router(vapi_webhook.router, prefix="/vapi",       tags=["VAPI"])
app.include_router(profile.router,      prefix="/profile",    tags=["Profile"])
app.include_router(vapi_llm.router, prefix="/vapi", tags=["VAPI"])

@app.get("/ping", tags=["Health"])
async def ping():
    return {
        "status": "ok",
        "service": "vocalyx-api",
        "pronunciation_backend": get_pronunciation_backend(),
        "legacy_acoustic_enabled": is_legacy_acoustic_enabled(),
        "workbench_asr_provider": get_workbench_asr_provider(),
        "workbench_strict_acoustic": is_workbench_strict_acoustic(),
        "workbench_acoustic_model": get_acoustic_model_name(),
        "workbench_acoustic_allow_heuristic_fallback": is_workbench_acoustic_fallback_enabled(),
        "workbench_preload_acoustic_model": should_preload_workbench_acoustic_model(),
    }
