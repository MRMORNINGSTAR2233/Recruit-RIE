"""
Recruiter-facing API endpoints.
"""

from typing import List
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
import tempfile
import os
import asyncio

from app.models import (
    JobDescriptionRequest, JobDescriptionResponse, 
    ResumeEvaluationResponse, JobListResponse, JobResultsResponse
)
from app.models.state import GraphState
from app.services import ai_service
from app.services.document_service import DocumentService
from app.database import DatabaseManager
from app.workflows import workflow
from app.core import logger

# Create router for recruiter endpoints
router = APIRouter(prefix="/recruiter", tags=["recruiters"])

@router.post("/job-descriptions/upload", response_model=JobDescriptionResponse)
async def create_job_description_from_file(
    job_title: str = Form(...),
    company: str = Form(...),
    additional_details: str = Form(""),
    jd_file: UploadFile = File(...)
):
    """
    Upload and process a job description file for the recruiter.
    Extracts text from the file, structures the JD using AI, and saves to database.
    """
    logger.info(f"Creating job description from file for {company} - {job_title}")
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{jd_file.filename}") as tmp_file:
            content = await jd_file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Extract text from the uploaded file
            doc_service = DocumentService()
            extracted_text = doc_service.extract_text_from_file(tmp_file_path)
            
            # Combine extracted text with additional details
            full_job_description = extracted_text
            if additional_details.strip():
                full_job_description += f"\n\nAdditional Details:\n{additional_details}"
            
            # Structure the job description using AI
            structured_reqs = await ai_service.structure_job_description(full_job_description)
            
            # Save to database
            job_id = DatabaseManager.create_job_description(
                job_title=job_title,
                company=company,
                full_text=full_job_description,
                structured_requirements=structured_reqs
            )
            
            logger.info(f"Job description created from file with ID: {job_id}")
            
            return JobDescriptionResponse(
                job_id=job_id,
                job_title=job_title,
                company=company,
                structured_requirements=structured_reqs,
                message="Job description created successfully from uploaded file"
            )
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
                
    except Exception as e:
        logger.error(f"Error creating job description from file: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create job description from file: {str(e)}")

@router.post("/job-descriptions", response_model=JobDescriptionResponse)
async def create_job_description(request: JobDescriptionRequest):
    """
    Upload and process a job description for the recruiter.
    Structures the JD using Gemini 2.0 and saves to database.
    """
    logger.info(f"Creating job description for {request.company} - {request.job_title}")
    
    try:
        # Structure the job description using Gemini 2.0
        structured_reqs = await ai_service.structure_job_description(request.job_description)
        
        # Save to database
        job_id = DatabaseManager.create_job_description(
            job_title=request.job_title,
            company=request.company,
            full_text=request.job_description,
            structured_requirements=structured_reqs
        )
        
        logger.info(f"Job description created with ID: {job_id}")
        
        return JobDescriptionResponse(
            job_id=job_id,
            job_title=request.job_title,
            company=request.company,
            structured_requirements=structured_reqs,
            message="Job description created successfully"
        )
        
    except Exception as e:
        logger.error(f"Error creating job description: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create job description: {str(e)}")

@router.post("/resumes/{job_id}", response_model=ResumeEvaluationResponse)
async def evaluate_resume_for_job(
    job_id: int,
    bias_free: bool = False,
    resume_file: UploadFile = File(...)
):
    """
    Evaluate a resume against a specific job description.
    Runs the full LangGraph workflow and saves results.
    """
    logger.info(f"Evaluating resume for job ID: {job_id}")
    
    try:
        # Verify job exists
        job_data = DatabaseManager.get_job_description(job_id)
        if not job_data:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{resume_file.filename}") as tmp_file:
            content = await resume_file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Initialize state for workflow
            initial_state = GraphState(
                job_id=job_id,
                job_description_text=None,
                job_requirements={},
                resume_file_path=tmp_file_path,
                resume_doc=None,
                resume_sections={},
                is_bias_free=bias_free,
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
            
            # Return response
            return ResumeEvaluationResponse(
                job_id=job_id,
                final_score=result['final_score'],
                verdict=result['verdict'],
                score_breakdown=result['score_breakdown'],
                missing_skills=result['missing_skills'],
                feedback=result['feedback'],
                candidate_name_redacted=None if bias_free else result.get('candidate_name', "Unknown")
            )
            
        finally:
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error evaluating resume: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to evaluate resume: {str(e)}")

@router.post("/resumes/{job_id}/bulk", response_model=List[ResumeEvaluationResponse])
async def bulk_evaluate_resumes(
    job_id: int,
    bias_free: bool = False,
    resume_files: List[UploadFile] = File(...)
):
    """
    Bulk evaluate multiple resumes against a specific job description.
    Processes all resumes and returns results sorted by score (highest first).
    """
    logger.info(f"Bulk evaluating {len(resume_files)} resumes for job ID: {job_id}")
    
    try:
        # Verify job exists
        job_data = DatabaseManager.get_job_description(job_id)
        if not job_data:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Validate file count
        if len(resume_files) > 50:  # Reasonable limit
            raise HTTPException(status_code=400, detail="Too many files. Maximum 50 resumes allowed per batch.")
        
        results = []
        temp_files = []
        
        try:
            # Process each resume
            for i, resume_file in enumerate(resume_files):
                logger.info(f"Processing resume {i+1}/{len(resume_files)}: {resume_file.filename}")
                
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{resume_file.filename}") as tmp_file:
                    content = await resume_file.read()
                    tmp_file.write(content)
                    tmp_file_path = tmp_file.name
                    temp_files.append(tmp_file_path)
                
                try:
                    # Initialize state for workflow
                    initial_state = GraphState(
                        job_id=job_id,
                        job_description_text=None,
                        job_requirements={},
                        resume_file_path=tmp_file_path,
                        resume_doc=None,
                        resume_sections={},
                        skills=[],
                        missing_skills=[],
                        final_score=0,
                        verdict="",
                        bias_free=bias_free
                    )
                    
                    # Run the evaluation workflow
                    result = await workflow.ainvoke(initial_state)
                    
                    # Create response
                    evaluation_response = ResumeEvaluationResponse(
                        job_id=job_id,
                        final_score=result['final_score'],
                        verdict=result['verdict'],
                        score_breakdown=result['score_breakdown'],
                        missing_skills=result['missing_skills'],
                        feedback=result['feedback'],
                        candidate_name_redacted=None if bias_free else result.get('candidate_name', resume_file.filename)
                    )
                    
                    results.append(evaluation_response)
                    
                except Exception as file_error:
                    logger.error(f"Error processing {resume_file.filename}: {file_error}")
                    # Add error result for this file
                    error_response = ResumeEvaluationResponse(
                        job_id=job_id,
                        final_score=0,
                        verdict="Low",
                        score_breakdown={
                            "skill_score": 0,
                            "experience_score": 0,
                            "education_score": 0,
                            "matched_skills": []
                        },
                        missing_skills=[],
                        feedback=f"Error processing {resume_file.filename}: {str(file_error)}",
                        candidate_name_redacted=resume_file.filename
                    )
                    results.append(error_response)
            
            # Sort results by score (highest first)
            results.sort(key=lambda x: x.final_score, reverse=True)
            
            logger.info(f"Bulk evaluation completed. Top candidate scored: {results[0].final_score if results else 0}")
            return results
            
        finally:
            # Clean up all temporary files
            for temp_file in temp_files:
                try:
                    os.unlink(temp_file)
                except:
                    pass  # Ignore cleanup errors
                    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in bulk evaluation: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process bulk resumes: {str(e)}")

@router.get("/jobs/{job_id}/results", response_model=JobResultsResponse)
async def get_job_results(job_id: int):
    """
    Get all evaluation results for a specific job, sorted by score.
    Powers the "Top Candidate Comparator" view.
    """
    logger.info(f"Fetching results for job ID: {job_id}")
    
    try:
        # Verify job exists and get job info
        job_data = DatabaseManager.get_job_description(job_id)
        if not job_data:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get all evaluations for this job
        evaluations = DatabaseManager.get_job_evaluations(job_id)
        
        return JobResultsResponse(
            job_id=job_id,
            job_title=job_data['job_title'],
            company=job_data['company'],
            total_applications=len(evaluations),
            evaluations=evaluations
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching job results: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch results: {str(e)}")

@router.get("/jobs", response_model=List[JobListResponse])
async def list_jobs():
    """
    List all available jobs for recruiters.
    """
    logger.info("Fetching all jobs")
    
    try:
        jobs = DatabaseManager.get_all_jobs()
        return [
            JobListResponse(
                id=job['id'],
                job_title=job['job_title'],
                company=job['company'],
                created_at=job['created_at']
            )
            for job in jobs
        ]
        
    except Exception as e:
        logger.error(f"Error listing jobs: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list jobs: {str(e)}")