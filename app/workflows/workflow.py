"""
LangGraph workflow definition and compilation.
"""

from langgraph.graph import StateGraph, START, END
from langgraph.graph.state import CompiledStateGraph
from app.models.state import GraphState
from app.workflows.nodes import (
    parse_and_sectionize_resume,
    redact_pii_if_needed,
    process_job_description,
    score_relevance,
    generate_verdict_and_feedback,
    save_recruiter_evaluation
)
from app.core import logger

def create_workflow() -> CompiledStateGraph:
    """
    Create and compile the LangGraph workflow for resume processing.
    """
    logger.info("Creating LangGraph workflow...")
    
    # Create the workflow graph
    workflow = StateGraph(GraphState)
    
    # Add nodes to the workflow
    workflow.add_node("parse_and_sectionize_resume", parse_and_sectionize_resume)
    workflow.add_node("redact_pii_if_needed", redact_pii_if_needed)
    workflow.add_node("process_job_description", process_job_description)
    workflow.add_node("score_relevance", score_relevance)
    workflow.add_node("generate_verdict_and_feedback", generate_verdict_and_feedback)
    workflow.add_node("save_recruiter_evaluation", save_recruiter_evaluation)
    
    # Define the workflow flow
    workflow.add_edge(START, "parse_and_sectionize_resume")
    workflow.add_edge("parse_and_sectionize_resume", "redact_pii_if_needed")
    workflow.add_edge("redact_pii_if_needed", "process_job_description")
    workflow.add_edge("process_job_description", "score_relevance")
    workflow.add_edge("score_relevance", "generate_verdict_and_feedback")
    workflow.add_edge("generate_verdict_and_feedback", "save_recruiter_evaluation")
    workflow.add_edge("save_recruiter_evaluation", END)
    
    # Compile the workflow
    compiled_workflow = workflow.compile()
    logger.info("LangGraph workflow created and compiled successfully")
    
    return compiled_workflow

# Create the global workflow instance
workflow = create_workflow()