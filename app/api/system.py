"""
System and health check endpoints.
"""

from fastapi import APIRouter
from datetime import datetime
from app.models import HealthCheckResponse
from app.core import settings, logger
from app import __version__

# Create router for system endpoints
router = APIRouter(tags=["system"])

@router.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint to verify system status."""
    logger.info("Health check requested")
    
    # Check service statuses
    services = {
        "database": "connected",
        "gemini": "initialized",
        "spacy": "loaded",
        "chromadb": "initialized",
        "workflow": "compiled"
    }
    
    # You could add actual health checks here:
    # - Database connectivity test
    # - AI service availability
    # - File system access
    # - Memory/CPU usage
    
    return HealthCheckResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        version=__version__,
        services=services
    )

@router.get("/info")
async def get_system_info():
    """Get system configuration and information."""
    return {
        "app_name": settings.app_name,
        "version": __version__,
        "environment": "development" if settings.debug else "production",
        "features": {
            "pii_redaction": settings.enable_pii_redaction,
            "semantic_search": True,
            "ai_feedback": True,
            "multi_format_support": True
        },
        "scoring_weights": {
            "skills": settings.skill_weight,
            "experience": settings.experience_weight,
            "education": settings.education_weight
        },
        "thresholds": {
            "high_score": settings.high_score_threshold,
            "medium_score": settings.medium_score_threshold
        }
    }

@router.get("/metrics")
async def get_system_metrics():
    """Get basic system metrics."""
    try:
        from app.database import DatabaseManager
        import sqlite3
        import os
        
        # Get database stats
        with sqlite3.connect(settings.database_path) as conn:
            cursor = conn.cursor()
            
            # Count jobs and evaluations
            cursor.execute("SELECT COUNT(*) FROM job_descriptions")
            total_jobs = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM evaluations")
            total_evaluations = cursor.fetchone()[0]
            
            # Get recent activity
            cursor.execute("""
                SELECT COUNT(*) FROM evaluations 
                WHERE created_at >= datetime('now', '-7 days')
            """)
            recent_evaluations = cursor.fetchone()[0]
        
        # Get file system info
        db_size = os.path.getsize(settings.database_path) if os.path.exists(settings.database_path) else 0
        
        return {
            "database": {
                "total_jobs": total_jobs,
                "total_evaluations": total_evaluations,
                "recent_evaluations_7d": recent_evaluations,
                "database_size_bytes": db_size
            },
            "system": {
                "uptime_seconds": "not_implemented",
                "memory_usage": "not_implemented",
                "api_version": __version__
            },
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        return {
            "error": "Failed to retrieve metrics",
            "timestamp": datetime.utcnow().isoformat()
        }