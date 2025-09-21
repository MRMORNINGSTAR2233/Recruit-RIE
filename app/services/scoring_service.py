"""
Scoring service for resume evaluation and matching.
"""

from typing import Dict, Any, List, Tuple
import chromadb
from chromadb.config import Settings
from app.core import settings as app_settings, logger

class ScoringService:
    """Service for handling resume scoring and matching operations."""
    
    def __init__(self):
        """Initialize the scoring service with ChromaDB."""
        try:
            self.chroma_client = chromadb.Client(Settings(
                persist_directory=app_settings.chroma_persist_directory,
                anonymized_telemetry=False
            ))
            
            # Get or create collections
            self.skills_collection = self.chroma_client.get_or_create_collection(
                name="skills_embeddings",
                metadata={"description": "Embeddings for skill matching"}
            )
            
            self.experience_collection = self.chroma_client.get_or_create_collection(
                name="experience_embeddings",
                metadata={"description": "Embeddings for experience matching"}
            )
            
            logger.info("ChromaDB initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise
    
    def calculate_skill_score(self, resume_text: str, required_skills: List[str]) -> Tuple[float, List[str], List[str]]:
        """
        Calculate skill matching score using advanced matching techniques.
        """
        logger.info(f"Calculating skill score for {len(required_skills)} required skills...")
        
        if not required_skills:
            return 100.0, [], []
        
        resume_lower = resume_text.lower()
        matched_skills = []
        missing_skills = []
        skill_scores = []
        
        # Skill synonyms and related technologies
        skill_synonyms = {
            'python': ['python', 'py', 'python3', 'python2', 'django', 'flask', 'fastapi'],
            'javascript': ['javascript', 'js', 'node.js', 'nodejs', 'react', 'vue', 'angular'],
            'java': ['java', 'spring', 'hibernate', 'maven', 'gradle'],
            'react': ['react', 'reactjs', 'react.js', 'jsx', 'react native'],
            'angular': ['angular', 'angularjs', 'angular2', 'typescript'],
            'vue': ['vue', 'vuejs', 'vue.js', 'nuxt'],
            'node': ['node', 'nodejs', 'node.js', 'express', 'npm'],
            'aws': ['aws', 'amazon web services', 'ec2', 's3', 'lambda', 'cloudformation'],
            'docker': ['docker', 'containerization', 'containers', 'kubernetes', 'k8s'],
            'sql': ['sql', 'mysql', 'postgresql', 'sqlite', 'database', 'rdbms'],
            'mongodb': ['mongodb', 'mongo', 'nosql', 'document database'],
            'git': ['git', 'github', 'gitlab', 'version control', 'bitbucket'],
            'machine learning': ['machine learning', 'ml', 'ai', 'artificial intelligence', 'tensorflow', 'pytorch'],
            'data science': ['data science', 'data analysis', 'pandas', 'numpy', 'jupyter']
        }
        
        # For each required skill, check for matches with varying scores
        for skill in required_skills:
            skill_lower = skill.lower().strip()
            skill_score = 0
            
            # Direct exact match (100 points)
            if skill_lower in resume_lower:
                skill_score = 100
                matched_skills.append(skill)
            else:
                # Check synonyms and related technologies (60-90 points)
                found_synonym = False
                if skill_lower in skill_synonyms:
                    for synonym in skill_synonyms[skill_lower]:
                        if synonym in resume_lower:
                            skill_score = max(skill_score, 80)  # Strong related match
                            found_synonym = True
                            break
                
                # Check partial matches (30-60 points)
                if not found_synonym:
                    # Split skill into words for partial matching
                    skill_words = skill_lower.split()
                    matched_words = sum(1 for word in skill_words if word in resume_lower)
                    if matched_words > 0:
                        skill_score = min(60, (matched_words / len(skill_words)) * 60)
                
                # Check for technology family matches (20-40 points)
                if skill_score == 0:
                    tech_families = {
                        'programming': ['programming', 'coding', 'development', 'software'],
                        'web': ['web', 'frontend', 'backend', 'full stack', 'ui', 'ux'],
                        'database': ['database', 'data', 'storage', 'query'],
                        'cloud': ['cloud', 'aws', 'azure', 'gcp', 'devops']
                    }
                    
                    for family, keywords in tech_families.items():
                        if any(keyword in skill_lower for keyword in keywords):
                            if any(keyword in resume_lower for keyword in keywords):
                                skill_score = 25  # Basic family match
                                break
                
                if skill_score >= 30:  # Consider it a match if score is reasonable
                    matched_skills.append(skill)
                else:
                    missing_skills.append(skill)
            
            skill_scores.append(skill_score)
        
        # Calculate weighted score considering importance distribution
        if skill_scores:
            # Give more weight to higher individual scores
            avg_score = sum(skill_scores) / len(skill_scores)
            # Apply bonus for having many strong matches
            match_bonus = min(20, len([s for s in skill_scores if s >= 80]) * 5)
            skill_score = min(100, avg_score + match_bonus)
        else:
            skill_score = 0
        
        logger.info(f"Skill score calculated: {skill_score:.1f}% ({len(matched_skills)}/{len(required_skills)} skills matched)")
        return skill_score, matched_skills, missing_skills
    
    def _calculate_semantic_skill_match(self, resume_text: str, missing_skills: List[str]) -> float:
        """
        Use ChromaDB for semantic skill matching.
        Returns additional score boost from semantic similarities.
        """
        if not missing_skills:
            return 0
        
        try:
            # For now, return a small boost for demonstration
            # In production, you would:
            # 1. Embed the resume text
            # 2. Query similar skills in ChromaDB
            # 3. Calculate semantic similarity scores
            semantic_boost = min(10, len(missing_skills) * 2)  # Max 10% boost
            return semantic_boost
        except Exception as e:
            logger.warning(f"Semantic matching failed: {e}")
            return 0
    
    def calculate_education_score(self, resume_text: str, education_reqs: Dict[str, Any]) -> int:
        """
        Calculate education matching score with comprehensive degree and field analysis.
        """
        logger.info("Calculating education matching score...")
        
        resume_lower = resume_text.lower()
        score = 0
        
        # Degree level scoring with hierarchy recognition
        degree_level = education_reqs.get("degree_level", "").lower()
        if degree_level:
            degree_hierarchy = {
                'phd': ['phd', 'ph.d', 'doctor', 'doctorate', 'doctoral'],
                'master': ['master', 'masters', 'msc', 'm.sc', 'ma', 'm.a', 'mba', 'm.b.a'],
                'bachelor': ['bachelor', 'bachelors', 'bsc', 'b.sc', 'ba', 'b.a', 'btech', 'b.tech', 'be', 'b.e'],
                'associate': ['associate', 'diploma', 'certificate'],
                'high school': ['high school', 'secondary', 'grade 12', '12th']
            }
            
            degree_scores = {
                'phd': 100, 'master': 90, 'bachelor': 80, 
                'associate': 60, 'high school': 40
            }
            
            candidate_degree_level = None
            candidate_degree_score = 0
            
            # Find the highest degree in resume
            for level, keywords in degree_hierarchy.items():
                if any(keyword in resume_lower for keyword in keywords):
                    if degree_scores[level] > candidate_degree_score:
                        candidate_degree_level = level
                        candidate_degree_score = degree_scores[level]
            
            # Score based on requirement vs candidate degree
            if candidate_degree_level:
                required_score = degree_scores.get(degree_level, 0)
                if candidate_degree_score >= required_score:
                    score += 70  # Meets or exceeds requirement
                elif candidate_degree_score >= required_score * 0.7:
                    score += 50  # Close to requirement
                else:
                    score += 30  # Below requirement but has some education
            else:
                score += 10  # No clear degree found
        
        # Field of study scoring with related fields recognition
        preferred_fields = education_reqs.get("preferred_fields", [])
        if preferred_fields:
            field_mappings = {
                'computer science': ['computer science', 'cs', 'software engineering', 'information technology', 'it'],
                'engineering': ['engineering', 'mechanical', 'electrical', 'civil', 'chemical', 'aerospace'],
                'business': ['business', 'management', 'mba', 'commerce', 'economics', 'finance'],
                'mathematics': ['mathematics', 'math', 'statistics', 'applied mathematics'],
                'data science': ['data science', 'data analytics', 'machine learning', 'artificial intelligence'],
                'design': ['design', 'graphic design', 'ui/ux', 'visual design', 'product design']
            }
            
            field_score = 0
            for field in preferred_fields:
                field_lower = field.lower()
                
                # Direct field match
                if field_lower in resume_lower:
                    field_score += 30
                    continue
                
                # Related field match
                found_related = False
                for main_field, related_fields in field_mappings.items():
                    if field_lower in related_fields or any(rf in field_lower for rf in related_fields):
                        if any(rf in resume_lower for rf in related_fields):
                            field_score += 20  # Related field match
                            found_related = True
                            break
                
                # Partial word match
                if not found_related:
                    field_words = field_lower.split()
                    matched_words = sum(1 for word in field_words if word in resume_lower)
                    if matched_words > 0:
                        field_score += min(15, (matched_words / len(field_words)) * 15)
            
            # Normalize field score to max 30 points
            max_field_score = len(preferred_fields) * 30
            if max_field_score > 0:
                normalized_field_score = min(30, (field_score / max_field_score) * 30)
                score += normalized_field_score
        
        score = min(100, score)  # Cap at 100
        logger.info(f"Education score calculated: {score}")
        return int(score)
    
    def calculate_final_score(self, skill_score: float, experience_score: int, education_score: int, resume_text: str = "") -> int:
        """
        Calculate weighted final score with additional quality factors and variance.
        """
        # Base weighted calculation
        base_score = (
            (skill_score * app_settings.skill_weight / 100) +
            (experience_score * app_settings.experience_weight / 100) +
            (education_score * app_settings.education_weight / 100)
        )
        
        # Apply quality adjustments if resume text is provided
        quality_adjustment = 0
        variance_factor = 0
        if resume_text:
            quality_adjustment = self._calculate_resume_quality_adjustment(resume_text)
            variance_factor = self._calculate_uniqueness_factor(resume_text)
        
        final_score = int(base_score + quality_adjustment + variance_factor)
        final_score = max(0, min(100, final_score))  # Ensure within bounds
        
        logger.info(f"Final score calculated: {final_score} (base: {base_score:.1f}, quality: {quality_adjustment:.1f}, variance: {variance_factor:.1f})")
        return final_score
    
    def _calculate_uniqueness_factor(self, resume_text: str) -> float:
        """
        Calculate a small variance factor based on resume characteristics to ensure differentiation.
        Range: -5 to +5 points
        """
        import hashlib
        
        # Create a hash-based factor for consistent but varied scoring
        text_hash = hashlib.md5(resume_text.encode()).hexdigest()
        hash_factor = (int(text_hash[:2], 16) % 21 - 10) / 2  # -5 to +5
        
        # Adjust based on resume length and content diversity
        word_count = len(resume_text.split())
        unique_words = len(set(resume_text.lower().split()))
        
        if word_count > 0:
            diversity_ratio = unique_words / word_count
            # Reward diverse vocabulary (indicates comprehensive experience)
            if diversity_ratio > 0.7:
                hash_factor += 2
            elif diversity_ratio < 0.3:
                hash_factor -= 1
        
        return max(-5, min(5, hash_factor))
    
    def _calculate_resume_quality_adjustment(self, resume_text: str) -> float:
        """
        Calculate quality adjustment based on resume presentation and completeness.
        Range: -10 to +10 points
        """
        adjustment = 0
        resume_lower = resume_text.lower()
        
        # Length and detail assessment (0 to +3 points)
        word_count = len(resume_text.split())
        if word_count >= 300:  # Detailed resume
            adjustment += 3
        elif word_count >= 150:  # Adequate detail
            adjustment += 1
        elif word_count < 50:  # Too brief
            adjustment -= 2
        
        # Professional sections presence (+2 points each, max +6)
        professional_sections = [
            ('work experience', ['experience', 'employment', 'work history', 'professional']),
            ('skills', ['skills', 'technical skills', 'competencies']),
            ('education', ['education', 'academic', 'university', 'college'])
        ]
        
        sections_found = 0
        for section_name, keywords in professional_sections:
            if any(keyword in resume_lower for keyword in keywords):
                sections_found += 1
        adjustment += min(6, sections_found * 2)
        
        # Contact information (+1 point)
        contact_indicators = ['email', '@', 'phone', 'linkedin', 'github']
        if any(indicator in resume_lower for indicator in contact_indicators):
            adjustment += 1
        
        # Professional formatting indicators (-2 to +2 points)
        if 'summary' in resume_lower or 'objective' in resume_lower:
            adjustment += 1
        if any(year in resume_text for year in ['2020', '2021', '2022', '2023', '2024']):
            adjustment += 1  # Recent/current experience
        
        # Negative indicators (-1 to -3 points each)
        negative_indicators = [
            ('excessive capitalization', lambda text: sum(1 for c in text if c.isupper()) / len(text) > 0.3),
            ('poor grammar patterns', lambda text: '  ' in text or text.count('\n\n\n') > 2)
        ]
        
        for indicator_name, check_func in negative_indicators:
            try:
                if check_func(resume_text):
                    adjustment -= 1
            except:
                pass
        
        return max(-10, min(10, adjustment))
    
    def determine_verdict(self, final_score: int) -> str:
        """
        Determine verdict based on score and thresholds.
        """
        if final_score >= app_settings.high_score_threshold:
            verdict = "High"
        elif final_score >= app_settings.medium_score_threshold:
            verdict = "Medium"
        else:
            verdict = "Low"
        
        logger.info(f"Verdict determined: {verdict}")
        return verdict
    
    def create_score_breakdown(self, skill_score: float, experience_score: int, 
                             education_score: int, matched_skills: List[str]) -> Dict[str, Any]:
        """Create detailed score breakdown."""
        return {
            "skill_score": int(skill_score),
            "experience_score": experience_score,
            "education_score": education_score,
            "matched_skills": matched_skills,
            "weights": {
                "skill_weight": app_settings.skill_weight,
                "experience_weight": app_settings.experience_weight,
                "education_weight": app_settings.education_weight
            }
        }

# Global scoring service instance
scoring_service = ScoringService()