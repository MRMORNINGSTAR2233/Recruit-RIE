"""
Ultimate Resume Intelligence Engine - Main Application
=====================================================

A comprehensive FastAPI backend for intelligent resume analysis and job matching.
Built with modular architecture, LangGraph workflows, and Google Gemini 2.0.

Author: AI Assistant
Date: September 20, 2025
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core import settings, logger
from app.database import init_database
from app.api import recruiter_router, candidate_router, system_router
from app import __version__

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown events."""
    # Startup
    logger.info("Starting Ultimate Resume Intelligence Engine...")
    
    # Initialize database
    init_database()
    
    # Log configuration
    logger.info(f"App: {settings.app_name} v{__version__}")
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"Database: {settings.database_path}")
    logger.info(f"ChromaDB: {settings.chroma_persist_directory}")
    logger.info("All services initialized successfully!")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Ultimate Resume Intelligence Engine...")

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description="AI-powered resume analysis and job matching system with LangGraph workflows",
    version=__version__,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allow_origins,
    allow_credentials=settings.allow_credentials,
    allow_methods=settings.allow_methods,
    allow_headers=settings.allow_headers,
)

# Add explicit OPTIONS handler for file uploads
@app.options("/recruiter/job-descriptions/upload")
async def preflight_job_upload():
    """Handle CORS preflight for job description file upload."""
    return {"message": "OK"}

@app.options("/recruiter/resumes/{job_id}")
async def preflight_resume_upload(job_id: int):
    """Handle CORS preflight for resume upload."""
    return {"message": "OK"}

@app.options("/recruiter/resumes/{job_id}/bulk")
async def preflight_bulk_resume_upload(job_id: int):
    """Handle CORS preflight for bulk resume upload."""
    return {"message": "OK"}

# Include API routers
app.include_router(recruiter_router)
app.include_router(candidate_router)
app.include_router(system_router)

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to the Ultimate Resume Intelligence Engine",
        "version": __version__,
        "documentation": "/docs",
        "health_check": "/health",
        "endpoints": {
            "recruiters": {
                "create_job": "POST /recruiter/job-descriptions",
                "evaluate_resume": "POST /recruiter/resumes/{job_id}",
                "get_results": "GET /recruiter/jobs/{job_id}/results",
                "list_jobs": "GET /recruiter/jobs"
            },
            "candidates": {
                "validate_resume": "POST /candidate/validate-resume",
                "quick_check": "POST /candidate/quick-check",
                "skill_suggestions": "GET /candidate/skill-suggestions"
            },
            "system": {
                "health": "GET /health",
                "info": "GET /info",
                "metrics": "GET /metrics"
            }
        }
    }

# Legacy endpoints for backward compatibility
@app.post("/job-descriptions")
async def legacy_create_job_description(*args, **kwargs):
    """Legacy endpoint - redirects to new recruiter endpoint."""
    from app.api.recruiter import create_job_description
    return await create_job_description(*args, **kwargs)

@app.post("/resumes/{job_id}")
async def legacy_evaluate_resume(*args, **kwargs):
    """Legacy endpoint - redirects to new recruiter endpoint."""
    from app.api.recruiter import evaluate_resume_for_job
    return await evaluate_resume_for_job(*args, **kwargs)

@app.get("/jobs")
async def legacy_list_jobs(*args, **kwargs):
    """Legacy endpoint - redirects to new recruiter endpoint."""
    from app.api.recruiter import list_jobs
    return await list_jobs(*args, **kwargs)

@app.get("/jobs/{job_id}/results")
async def legacy_get_job_results(*args, **kwargs):
    """Legacy endpoint - redirects to new recruiter endpoint."""
    from app.api.recruiter import get_job_results
    return await get_job_results(*args, **kwargs)

@app.post("/validate-resume")
async def legacy_validate_resume(*args, **kwargs):
    """Legacy endpoint - redirects to new candidate endpoint."""
    from app.api.candidate import validate_resume
    return await validate_resume(*args, **kwargs)

if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting server on {settings.host}:{settings.port}")
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )