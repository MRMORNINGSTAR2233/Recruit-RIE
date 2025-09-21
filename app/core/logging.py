"""
Logging configuration for the Ultimate Resume Intelligence Engine.
"""

import logging
import sys
from pathlib import Path
from app.core.config import settings

def setup_logging():
    """Configure logging for the application."""
    
    # Create logs directory
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Configure logging format
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper()),
        format=log_format,
        handlers=[
            # Console handler
            logging.StreamHandler(sys.stdout),
            # File handler
            logging.FileHandler(log_dir / "app.log"),
        ]
    )
    
    # Create application logger
    logger = logging.getLogger("resume_intelligence")
    
    # Create workflow logger for LangGraph
    workflow_logger = logging.getLogger("workflow")
    workflow_handler = logging.FileHandler(log_dir / "workflow.log")
    workflow_handler.setFormatter(logging.Formatter(log_format))
    workflow_logger.addHandler(workflow_handler)
    
    # Create API logger
    api_logger = logging.getLogger("api")
    api_handler = logging.FileHandler(log_dir / "api.log")
    api_handler.setFormatter(logging.Formatter(log_format))
    api_logger.addHandler(api_handler)
    
    return logger

# Initialize logging
logger = setup_logging()