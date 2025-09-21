"""
Database initialization and schema setup.
"""

import sqlite3
import json
from pathlib import Path
from typing import List
from app.core import settings, logger

def init_database():
    """Initialize SQLite database with required tables."""
    logger.info("Initializing database...")
    
    # Ensure database directory exists
    db_path = Path(settings.database_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(settings.database_path)
    cursor = conn.cursor()
    
    # Create job_descriptions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_descriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_title TEXT NOT NULL,
            company TEXT NOT NULL,
            full_text TEXT NOT NULL,
            structured_requirements TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create evaluations table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL,
            relevance_score INTEGER NOT NULL,
            verdict TEXT NOT NULL,
            score_breakdown TEXT NOT NULL,
            missing_skills TEXT NOT NULL,
            feedback_for_student TEXT NOT NULL,
            candidate_name_redacted TEXT,
            original_resume_filename TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES job_descriptions (id)
        )
    """)
    
    # Create indexes for better performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_evaluations_job_id ON evaluations(job_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_evaluations_score ON evaluations(relevance_score)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_job_descriptions_company ON job_descriptions(company)")
    
    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")

def get_connection():
    """Get a database connection."""
    return sqlite3.connect(settings.database_path)

class DatabaseManager:
    """Database manager for handling all database operations."""
    
    @staticmethod
    def create_job_description(job_title: str, company: str, full_text: str, structured_requirements: dict) -> int:
        """Create a new job description and return its ID."""
        logger.info(f"Creating job description: {job_title} at {company}")
        
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO job_descriptions (job_title, company, full_text, structured_requirements)
                VALUES (?, ?, ?, ?)
            """, (job_title, company, full_text, json.dumps(structured_requirements)))
            
            job_id = cursor.lastrowid
            conn.commit()
            
        logger.info(f"Job description created with ID: {job_id}")
        return job_id
    
    @staticmethod
    def get_job_description(job_id: int) -> dict:
        """Get job description by ID."""
        logger.info(f"Fetching job description: {job_id}")
        
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, job_title, company, full_text, structured_requirements, created_at
                FROM job_descriptions WHERE id = ?
            """, (job_id,))
            
            result = cursor.fetchone()
            
        if result:
            return {
                "id": result[0],
                "job_title": result[1],
                "company": result[2],
                "full_text": result[3],
                "structured_requirements": json.loads(result[4]),
                "created_at": result[5]
            }
        return None
    
    @staticmethod
    def get_all_jobs() -> List[dict]:
        """Get all job descriptions."""
        logger.info("Fetching all job descriptions")
        
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, job_title, company, created_at 
                FROM job_descriptions 
                ORDER BY created_at DESC
            """)
            
            results = cursor.fetchall()
            
        return [
            {
                "id": row[0],
                "job_title": row[1],
                "company": row[2],
                "created_at": row[3]
            }
            for row in results
        ]
    
    @staticmethod
    def create_evaluation(job_id: int, relevance_score: int, verdict: str, 
                         score_breakdown: dict, missing_skills: list, 
                         feedback: str, candidate_name: str, filename: str) -> int:
        """Create a new evaluation record."""
        logger.info(f"Creating evaluation for job {job_id}")
        
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO evaluations (
                    job_id, relevance_score, verdict, score_breakdown, 
                    missing_skills, feedback_for_student, candidate_name_redacted,
                    original_resume_filename
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job_id, relevance_score, verdict,
                json.dumps(score_breakdown), json.dumps(missing_skills),
                feedback, candidate_name, filename
            ))
            
            evaluation_id = cursor.lastrowid
            conn.commit()
            
        logger.info(f"Evaluation created with ID: {evaluation_id}")
        return evaluation_id
    
    @staticmethod
    def get_job_evaluations(job_id: int) -> List[dict]:
        """Get all evaluations for a specific job."""
        logger.info(f"Fetching evaluations for job {job_id}")
        
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, relevance_score, verdict, score_breakdown, missing_skills,
                       feedback_for_student, candidate_name_redacted, original_resume_filename,
                       created_at
                FROM evaluations 
                WHERE job_id = ? 
                ORDER BY relevance_score DESC
            """, (job_id,))
            
            results = cursor.fetchall()
            
        return [
            {
                "evaluation_id": row[0],
                "score": row[1],
                "verdict": row[2],
                "score_breakdown": json.loads(row[3]),
                "missing_skills": json.loads(row[4]),
                "feedback": row[5],
                "candidate_name": row[6] or "Anonymous",
                "resume_filename": row[7],
                "evaluated_at": row[8]
            }
            for row in results
        ]