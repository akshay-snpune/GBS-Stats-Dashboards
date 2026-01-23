"""
GBS Statistics Aggregation Platform - FastAPI Backend

A production-ready statistics aggregation service that collects,
normalizes, and serves statistics from multiple external applications.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import statistics, registry
from app.db import init_db
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Lifecycle manager for the FastAPI application.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting GBS Statistics Aggregation Platform")
    logger.info("Initializing database...")
    
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down GBS Statistics Aggregation Platform")


app = FastAPI(
    title="GBS Statistics Aggregation Platform",
    description="Centralized statistics collection and aggregation service",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vue dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(registry.router, prefix="/api/apps", tags=["Application Registry"])
app.include_router(statistics.router, prefix="/api/stats", tags=["Statistics"])


@app.get("/", tags=["Health"])
async def root() -> dict[str, str]:
    """
    Root endpoint - Health check.
    
    Returns:
        dict: Basic API information
    """
    return {
        "name": "GBS Statistics Aggregation Platform",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    """
    Health check endpoint.
    
    Returns:
        dict: Service health status
    """
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
