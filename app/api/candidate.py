"""
Candidate-facing API endpoints.
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
import tempfile
import os

from app.models import CandidateValidationResponse
from app.models.state import GraphState
from app.workflows import workflow
from app.core import logger

# Create router for candidate endpoints
router = APIRouter(prefix="/candidate", tags=["candidates"])

@router.post("/validate-resume", response_model=CandidateValidationResponse)
async def validate_resume(
    resume_file: UploadFile = File(...),
    job_description_text: str = Form(...)
):
    """
    Candidate self-assessment endpoint. 
    Analyzes resume against provided job description without saving to database.
    """
    logger.info("Processing candidate resume validation")
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{resume_file.filename}") as tmp_file:
            content = await resume_file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Initialize state for workflow (no job_id to skip database save)
            initial_state = GraphState(
                job_id=None,  # This ensures save_recruiter_evaluation is skipped
                job_description_text=job_description_text,
                job_requirements={},
                resume_file_path=tmp_file_path,
                resume_doc=None,
                resume_sections={},
                is_bias_free=False,  # Candidates can see their own names
                score_breakdown={},
                final_score=0,
                verdict="",
                missing_skills=[],
                feedback="",
                error=None,
                candidate_name=None,
                original_filename=resume_file.filename
            )
            
            # Run the workflow
            result = await workflow.ainvoke(initial_state)
            
            # Check for errors
            if result.get('error'):
                raise HTTPException(status_code=400, detail=result['error'])
            
            # Return response (ephemeral - not saved to database)
            return CandidateValidationResponse(
                final_score=result['final_score'],
                verdict=result['verdict'],
                score_breakdown=result['score_breakdown'],
                missing_skills=result['missing_skills'],
                feedback=result['feedback']
            )
            
        finally:
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error validating resume: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to validate resume: {str(e)}")

@router.post("/quick-check")
async def quick_skill_check(
    skills: str = Form(..., description="Comma-separated list of skills"),
    job_description_text: str = Form(...)
):
    """
    Quick skill check without resume upload.
    Analyzes provided skills against job requirements.
    """
    logger.info("Processing quick skill check")
    
    try:
        from app.services import ai_service, scoring_service
        
        # Structure job description
        job_requirements = await ai_service.structure_job_description(job_description_text)
        
        # Get required skills
        required_skills = (
            job_requirements.get('must_have_skills', []) + 
            job_requirements.get('good_to_have_skills', [])
        )
        
        # Calculate skill match
        skill_score, matched_skills, missing_skills = scoring_service.calculate_skill_score(
            skills, required_skills
        )
        
        return {
            "skill_match_percentage": int(skill_score),
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "total_required_skills": len(required_skills),
            "recommendation": "High potential" if skill_score >= 70 else 
                           "Good match" if skill_score >= 50 else "Consider skill development"
        }
        
    except Exception as e:
        logger.error(f"Error in quick skill check: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to perform skill check: {str(e)}")

@router.get("/skill-suggestions")
async def get_skill_suggestions(domain: str = "technology"):
    """
    Get trending skill suggestions for candidates.
    """
    logger.info(f"Getting skill suggestions for domain: {domain}")
    
    # This would typically query a skills database or API
    # For now, return some sample suggestions based on domain
    skill_suggestions = {
        "technology": [
            "Python", "JavaScript", "React", "Node.js", "Docker", "Kubernetes",
            "AWS", "Machine Learning", "Data Science", "FastAPI", "PostgreSQL",
            "Git", "CI/CD", "Microservices", "REST APIs", "GraphQL"
        ],
        "marketing": [
            "Digital Marketing", "SEO", "Social Media Marketing", "Content Marketing",
            "Google Analytics", "PPC Advertising", "Email Marketing", "CRM",
            "Marketing Automation", "Data Analysis", "A/B Testing"
        ],
        "design": [
            "UI/UX Design", "Figma", "Adobe Creative Suite", "Sketch",
            "Prototyping", "User Research", "Wireframing", "Design Systems",
            "Responsive Design", "Accessibility", "Design Thinking"
        ]
    }
    
    return {
        "domain": domain,
        "suggested_skills": skill_suggestions.get(domain, skill_suggestions["technology"]),
        "trending": True,
        "last_updated": "2024-09-20"
    }