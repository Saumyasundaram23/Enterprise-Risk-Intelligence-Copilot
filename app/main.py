from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import get_settings
from app.api.routes import router as api_router
from app.monitoring.tracing import setup_tracing


@asynccontextmanager
async def lifespan(application: FastAPI):
    settings = get_settings()
    setup_tracing(settings)
    yield


app = FastAPI(
    title="Enterprise Risk Intelligence Copilot",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/v1")


@app.get("/")
def root():
    return {
        "service": "Enterprise Risk Intelligence Copilot",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/v1/health",
    }
