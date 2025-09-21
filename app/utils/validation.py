"""
Validation utilities for the application.
"""

import re
from typing import Any, Dict, List
from app.core import logger

def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone: str) -> bool:
    """Validate phone number format."""
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    # Check if it's between 10-15 digits
    return 10 <= len(digits_only) <= 15

def sanitize_text(text: str, max_length: int = 10000) -> str:
    """
    Sanitize text input by removing potentially harmful content.
    """
    if not text:
        return ""
    
    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length]
        logger.warning(f"Text truncated to {max_length} characters")
    
    # Remove potential script tags and other harmful content
    text = re.sub(r'<script.*?</script>', '', text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r'<.*?>', '', text)  # Remove HTML tags
    
    return text.strip()

def validate_skill_list(skills: List[str]) -> List[str]:
    """
    Validate and clean a list of skills.
    """
    if not skills:
        return []
    
    validated_skills = []
    for skill in skills:
        if isinstance(skill, str) and skill.strip():
            # Clean the skill name
            clean_skill = re.sub(r'[^\w\s\+\#\-\.]', '', skill.strip())
            if len(clean_skill) <= 50:  # Reasonable skill name length
                validated_skills.append(clean_skill)
    
    return validated_skills

def validate_score_range(score: Any, min_val: int = 0, max_val: int = 100) -> int:
    """
    Validate and clamp score to valid range.
    """
    try:
        score = int(score)
        return max(min_val, min(max_val, score))
    except (ValueError, TypeError):
        logger.warning(f"Invalid score value: {score}, defaulting to {min_val}")
        return min_val

def validate_json_structure(data: Dict[str, Any], required_keys: List[str]) -> bool:
    """
    Validate that a dictionary contains all required keys.
    """
    if not isinstance(data, dict):
        return False
    
    return all(key in data for key in required_keys)

def clean_filename(filename: str) -> str:
    """
    Clean filename by removing potentially harmful characters.
    """
    if not filename:
        return "unnamed_file"
    
    # Remove path components
    filename = os.path.basename(filename)
    
    # Replace problematic characters
    clean_name = re.sub(r'[^\w\-_\.]', '_', filename)
    
    # Ensure it's not too long
    if len(clean_name) > 255:
        name_part = clean_name[:200]
        ext_part = clean_name[-50:] if '.' in clean_name[-50:] else ''
        clean_name = name_part + ext_part
    
    return clean_name

def extract_years_experience(text: str) -> int:
    """
    Extract years of experience from text using regex patterns.
    """
    if not text:
        return 0
    
    text_lower = text.lower()
    
    # Look for patterns like "5 years", "3+ years", "2-4 years"
    patterns = [
        r'(\d+)\+?\s*years?\s*(?:of\s*)?(?:experience|exp)',
        r'(\d+)\s*(?:-|to)\s*\d+\s*years?\s*(?:of\s*)?(?:experience|exp)',
        r'(?:experience|exp).*?(\d+)\+?\s*years?',
        r'(\d+)\+?\s*yrs?\s*(?:of\s*)?(?:experience|exp)'
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text_lower)
        if matches:
            try:
                return int(matches[0])
            except ValueError:
                continue
    
    return 0

import os  # Add missing import