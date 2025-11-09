"""
Main FastAPI Application
Student AI Companion - Psychology CAG Chatbot
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from loguru import logger
import sys

from app.config import get_settings, ensure_data_directories
from app.routes import chat, student, analytics, engagement
from app.services.vector_store import vector_store


# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="INFO"
)
logger.add(
    "logs/app.log",
    rotation="100 MB",
    retention="10 days",
    level="DEBUG"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting Student AI Companion application...")

    settings = get_settings()

    # Ensure data directories exist
    ensure_data_directories()
    logger.info("Data directories initialized")

    # Initialize vector store with psychology knowledge
    doc_count = vector_store.get_collection_count()
    if doc_count == 0:
        logger.info("Populating vector store with psychology knowledge...")
        vector_store.populate_psychology_knowledge()
        logger.info(f"Vector store initialized with {vector_store.get_collection_count()} documents")
    else:
        logger.info(f"Vector store already contains {doc_count} documents")

    logger.info("Application startup complete!")

    yield

    # Shutdown
    logger.info("Shutting down Student AI Companion application...")


# Create FastAPI app
app = FastAPI(
    title="Student AI Companion",
    description="Psychology-focused AI chatbot with Cache Augmented Generation for students (Grades 6-12)",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(chat.router)
app.include_router(student.router)
app.include_router(analytics.router)
app.include_router(engagement.router)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Student AI Companion API",
        "version": "1.0.0",
        "description": "Psychology-focused CAG chatbot for students",
        "status": "running"
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    settings = get_settings()

    return {
        "status": "healthy",
        "vector_store_documents": vector_store.get_collection_count(),
        "api_configured": bool(settings.openai_api_key)
    }


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal server error occurred",
            "type": type(exc).__name__
        }
    )


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )
