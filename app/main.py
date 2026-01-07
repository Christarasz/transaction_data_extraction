import logging
import threading
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.consumer import start_kafka_consumer
from config.settings import settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    # Startup
    logger.info("=" * 60)
    logger.info(f"Starting {settings.service_name} v{settings.service_version}")
    logger.info("=" * 60)
    logger.info(f"FastAPI running on: http://{settings.fastapi_host}:{settings.fastapi_port}")
    logger.info(f"Swagger UI: http://{settings.fastapi_host}:{settings.fastapi_port}/docs")
    logger.info("=" * 60)
    
    # Start Kafka consumer in background thread
    kafka_thread = threading.Thread(target=start_kafka_consumer, daemon=True)
    kafka_thread.start()
    logger.info("✓ Kafka consumer started in background thread")
    
    yield
    
    # Shutdown
    logger.info("Shutting down service...")
    logger.info("Service shutdown complete")


# Create FastAPI app
app = FastAPI(
    title=settings.fastapi_title,
    description=settings.fastapi_description,
    version=settings.service_version,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router, tags=["extraction"])


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with service information"""
    return {
        "service": settings.service_name,
        "version": settings.service_version,
        "status": "running",
        "mode": "hybrid (FastAPI + Kafka Consumer)",
        "endpoints": {
            "extract": "/extract (POST - manual extraction)",
            "categories": "/categories (GET - list available categories)",
            "health": "/health (GET - health check)",
            "docs": "/docs (Swagger UI)"
        },
        "kafka_consumer": {
            "topic": settings.topic_classification_results,
            "status": "running in background"
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.fastapi_host,
        port=settings.fastapi_port,
        reload=settings.fastapi_debug
    )