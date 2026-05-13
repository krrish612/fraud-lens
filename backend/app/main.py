from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from .core.config import get_settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("fraudlens")

settings = get_settings()

# Model version - will be loaded from actual model file
MODEL_VERSION = "iforest-v2.1.0"
START_TIME = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown."""
    global START_TIME
    START_TIME = time.time()
    logger.info(f"FraudLens API starting - Model: {MODEL_VERSION}")
    logger.info(f"Environment: {settings.app_env}")
    yield
    logger.info("FraudLens API shutting down")


app = FastAPI(
    title="FraudLens API",
    description="Real-Time Fraud Explainability API for Payment Rails",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "service": "FraudLens",
        "version": "1.0.0",
        "docs": "/docs"
    }


from .api.v1.endpoints import health, score, audit, feedback, transactions

app.include_router(health.router, prefix="/v1", tags=["Health"])
app.include_router(score.router, prefix="/v1", tags=["Scoring"])
app.include_router(audit.router, prefix="/v1", tags=["Audit"])
app.include_router(transactions.router, prefix="/v1", tags=["Transactions"])
app.include_router(feedback.router, prefix="/v1", tags=["Feedback"])