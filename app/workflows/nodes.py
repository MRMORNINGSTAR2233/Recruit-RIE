"""
LangGraph workflow nodes for resume processing pipeline.
"""

import os
from typing import Dict, Any
from app.models.state import GraphState
from app.services import document_service, ai_service, scoring_service
from app.database import DatabaseManager
from app.core import logger

async def parse_and_sectionize_resume(state: GraphState) -> GraphState:
    """
    Node 1: Parse resume file and create spaCy Doc object with section identification.
    """
    logger.info("Node 1: Parsing and sectionizing resume...")
    
    try:
        # Parse resume and extract sections
        doc, sections = document_service.parse_and_sectionize(state['resume_file_path'])
        
        # Store results in state
        state['resume_doc'] = doc
        state['resume_sections'] = sections
        
        # Extract candidate name if not bias-free
        if not state['is_bias_free']:
            candidate_name = document_service.extract_candidate_name(doc)
            state['candidate_name'] = candidate_name
        
        logger.info("Resume parsed and sectionized successfully")
        return state
        
    except Exception as e:
        logger.error(f"Error in parse_and_sectionize_resume: {e}")
        state['error'] = f"Failed to parse resume: {str(e)}"
        return state

async def redact_pii_if_needed(state: GraphState) -> GraphState:
    """
    Node 2: Conditionally redact PII based on bias_free flag.
    """
    logger.info("Node 2: Checking if PII redaction is needed...")
    
    try:
        if state['is_bias_free'] and state['resume_doc']:
            # Get original text and redact PII
            original_text = state['resume_doc'].text
            redacted_doc, redacted_text = document_service.redact_pii(state['resume_doc'], original_text)
            
            # Update state with redacted content
            state['resume_doc'] = redacted_doc
            
            logger.info("PII redaction completed")
        else:
            logger.info("PII redaction skipped")
        
        return state
        
    except Exception as e:
        logger.error(f"Error in redact_pii_if_needed: {e}")
        state['error'] = f"Failed to redact PII: {str(e)}"
        return state

async def process_job_description(state: GraphState) -> GraphState:
    """
    Node 3: Process job description - either fetch from DB or structure on-the-fly.
    """
    logger.info("Node 3: Processing job description...")
    
    try:
        if state['job_id']:
            # Fetch from database
            job_data = DatabaseManager.get_job_description(state['job_id'])
            if job_data:
                state['job_requirements'] = job_data['structured_requirements']
                logger.info("Job requirements fetched from database")
            else:
                raise ValueError(f"Job ID {state['job_id']} not found")
                
        elif state['job_description_text']:
            # Structure on-the-fly using Gemini 2.0
            structured_reqs = await ai_service.structure_job_description(state['job_description_text'])
            state['job_requirements'] = structured_reqs
            logger.info("Job requirements structured on-the-fly")
            
        else:
            raise ValueError("Neither job_id nor job_description_text provided")
        
        return state
        
    except Exception as e:
        logger.error(f"Error in process_job_description: {e}")
        state['error'] = f"Failed to process job description: {str(e)}"
        return state

async def score_relevance(state: GraphState) -> GraphState:
    """
    Node 4: Perform multi-faceted scoring (Skills: 50%, Experience: 30%, Education: 20%).
    """
    logger.info("Node 4: Scoring resume relevance...")
    
    try:
        if not state['resume_doc'] or not state['job_requirements']:
            raise ValueError("Missing resume document or job requirements")
        
        resume_text = state['resume_doc'].text
        job_reqs = state['job_requirements']
        
        # Calculate skill score (configurable weight)
        all_skills = job_reqs.get('must_have_skills', []) + job_reqs.get('good_to_have_skills', [])
        skill_score, matched_skills, missing_skills = scoring_service.calculate_skill_score(
            resume_text, all_skills
        )
        
        # Calculate experience score (configurable weight)
        experience_reqs = job_reqs.get('experience_requirements', {})
        experience_score = await ai_service.calculate_experience_score(resume_text, experience_reqs)
        
        # Calculate education score (configurable weight)
        education_reqs = job_reqs.get('education_requirements', {})
        education_score = scoring_service.calculate_education_score(resume_text, education_reqs)
        
        # Calculate weighted final score
        final_score = scoring_service.calculate_final_score(
            skill_score, experience_score, education_score, resume_text
        )
        
        # Create score breakdown
        score_breakdown = scoring_service.create_score_breakdown(
            skill_score, experience_score, education_score, matched_skills
        )
        
        # Store results
        state['score_breakdown'] = score_breakdown
        state['final_score'] = final_score
        state['missing_skills'] = missing_skills
        
        logger.info(f"Scoring completed. Final score: {final_score}")
        return state
        
    except Exception as e:
        logger.error(f"Error in score_relevance: {e}")
        state['error'] = f"Failed to score relevance: {str(e)}"
        return state

async def generate_verdict_and_feedback(state: GraphState) -> GraphState:
    """
    Node 5: Generate verdict and personalized feedback.
    """
    logger.info("Node 5: Generating verdict and feedback...")
    
    try:
        # Determine verdict based on score
        verdict = scoring_service.determine_verdict(state['final_score'])
        state['verdict'] = verdict
        
        # Generate personalized feedback
        feedback = await ai_service.generate_feedback(
            state['final_score'],
            verdict,
            state['score_breakdown'],
            state['missing_skills'],
            state['job_requirements']
        )
        state['feedback'] = feedback
        
        logger.info(f"Verdict: {verdict}, Feedback generated")
        return state
        
    except Exception as e:
        logger.error(f"Error in generate_verdict_and_feedback: {e}")
        state['error'] = f"Failed to generate verdict and feedback: {str(e)}"
        return state

async def save_recruiter_evaluation(state: GraphState) -> GraphState:
    """
    Node 6: Save evaluation results to database (only for recruiter workflow).
    """
    logger.info("Node 6: Saving recruiter evaluation...")
    
    try:
        if state['job_id'] is None:
            logger.info("Skipping save - no job_id (candidate workflow)")
            return state
        
        # Save evaluation to database
        evaluation_id = DatabaseManager.create_evaluation(
            job_id=state['job_id'],
            relevance_score=state['final_score'],
            verdict=state['verdict'],
            score_breakdown=state['score_breakdown'],
            missing_skills=state['missing_skills'],
            feedback=state['feedback'],
            candidate_name=state.get('candidate_name'),
            filename=state['original_filename']
        )
        
        logger.info(f"Evaluation saved to database with ID: {evaluation_id}")
        return state
        
    except Exception as e:
        logger.error(f"Error in save_recruiter_evaluation: {e}")
        state['error'] = f"Failed to save evaluation: {str(e)}"
        return state