"""API package initialization."""

from .recruiter import router as recruiter_router
from .candidate import router as candidate_router
from .system import router as system_router

__all__ = ["recruiter_router", "candidate_router", "system_router"]