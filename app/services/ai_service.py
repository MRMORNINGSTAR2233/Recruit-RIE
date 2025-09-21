"""
AI services for LLM interactions and document processing.
"""

import json
from typing import Dict, Any, List, Tuple
from groq import Groq
from app.core import settings, logger

class AIService:
    """Service for handling AI-related operations."""
    
    def __init__(self):
        """Initialize the AI service with Groq or Gemini model."""
        try:
            if settings.use_groq and settings.groq_api_key:
                self.use_groq = True
                self.groq_client = Groq(api_key=settings.groq_api_key)
                logger.info(f"Groq AI initialized with model: {settings.groq_model}")
            else:
                self.use_groq = False
                from langchain_google_genai import ChatGoogleGenerativeAI
                self.llm = ChatGoogleGenerativeAI(
                    model=settings.gemini_model,
                    temperature=settings.gemini_temperature,
                    api_key=settings.google_api_key,
                    max_tokens=settings.gemini_max_tokens
                )
                logger.info("Gemini 2.0 initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize AI service: {e}")
            raise
    
    async def _groq_call(self, prompt: str) -> str:
        """Make a call to Groq API."""
        try:
            response = self.groq_client.chat.completions.create(
                model=settings.groq_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=settings.groq_temperature,
                max_tokens=settings.groq_max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Groq API call failed: {e}")
            raise

    async def structure_job_description(self, job_description: str) -> Dict[str, Any]:
        """
        Use AI to structure a raw job description into standardized format.
        """
        logger.info("Structuring job description with AI...")
        
        prompt = f"""Analyze this job description and extract key requirements as JSON:

{job_description}

Extract:
- Must-have technical skills
- Years of experience required
- Education requirements
- Key responsibilities

Respond with valid JSON:
{{"must_have_skills":["skill1","skill2","skill3"],"experience_years":3,"education":"Bachelor's","responsibilities":["task1","task2"]}}"""

        try:
            if self.use_groq:
                response_content = await self._groq_call(prompt)
            else:
                response = await self.llm.ainvoke(prompt)
                response_content = response.content
                
            structured_data = json.loads(response_content)
            logger.info("Job description structured successfully")
            return {
                "must_have_skills": structured_data.get("must_have_skills", []),
                "good_to_have_skills": [],
                "experience_requirements": {
                    "years_required": structured_data.get("experience_years", 0),
                    "specific_experience": []
                },
                "education_requirements": {
                    "degree_level": structured_data.get("education", ""),
                    "preferred_fields": []
                },
                "key_responsibilities": structured_data.get("responsibilities", []),
                "company_benefits": []
            }
        except Exception as e:
            logger.error(f"Error structuring job description: {e}")
            # Return default structure if parsing fails
            return {
                "must_have_skills": [],
                "good_to_have_skills": [],
                "experience_requirements": {"years_required": 0, "specific_experience": []},
                "education_requirements": {"degree_level": "", "preferred_fields": []},
                "key_responsibilities": [],
                "company_benefits": []
            }

    async def quick_resume_evaluation(self, resume_text: str, job_requirements: str) -> Dict[str, Any]:
        """
        Fast single-call resume evaluation.
        """
        logger.info("Quick resume evaluation with AI...")
        
        prompt = f"""Resume: {resume_text[:400]}
Job: {job_requirements[:200]}

Rate 0-100 and provide verdict (High/Medium/Low):
{{"score":85,"verdict":"High","feedback":"Strong match"}}"""

        try:
            if self.use_groq:
                response_content = await self._groq_call(prompt)
            else:
                response = await self.llm.ainvoke(prompt)
                response_content = response.content
                
            result = json.loads(response_content)
            return {
                "final_score": result.get("score", 70),
                "verdict": result.get("verdict", "Medium"),
                "feedback": result.get("feedback", "Good candidate"),
                "score_breakdown": {
                    "skill_score": result.get("score", 70),
                    "experience_score": result.get("score", 70),
                    "education_score": result.get("score", 70),
                    "matched_skills": []
                },
                "missing_skills": []
            }
        except Exception as e:
            logger.error(f"Quick evaluation failed: {e}")
            return {
                "final_score": 70,
                "verdict": "Medium", 
                "feedback": "Good candidate overall",
                "score_breakdown": {
                    "skill_score": 70,
                    "experience_score": 70,
                    "education_score": 70,
                    "matched_skills": []
                },
                "missing_skills": []
            }

    async def calculate_experience_score(self, resume_text: str, experience_reqs: Dict[str, Any]) -> int:
        """
        Calculate experience matching score using advanced AI analysis.
        """
        logger.info("Calculating experience matching score...")
        
        # Extract experience requirements
        years_required = experience_reqs.get('years_required', 0)
        relevant_experience = experience_reqs.get('relevant_experience', [])
        seniority_level = experience_reqs.get('seniority_level', 'mid')
        
        # Create comprehensive prompt for AI analysis
        prompt = f"""Analyze this resume and rate the candidate's experience from 0-100 based on these criteria:

REQUIREMENTS:
- Years Required: {years_required} years
- Relevant Experience: {', '.join(relevant_experience) if relevant_experience else 'General professional experience'}
- Seniority Level: {seniority_level}

RESUME TEXT:
{resume_text[:1500]}

SCORING CRITERIA:
1. Years of Experience (40 points):
   - Extract total years of professional experience
   - Compare with required years
   - Award full points if meets/exceeds, partial if close

2. Relevant Experience (40 points):
   - How well does experience match required areas?
   - Look for specific technologies, industries, roles mentioned
   - Consider progression and depth of experience

3. Seniority Indicators (20 points):
   - Leadership roles, team management
   - Senior titles, project ownership
   - Mentoring, architecture decisions

RESPONSE FORMAT:
Provide ONLY a number between 0-100. Consider:
- 90-100: Exceptional fit, exceeds requirements
- 70-89: Strong fit, meets requirements well
- 50-69: Moderate fit, some gaps
- 30-49: Weak fit, significant gaps
- 0-29: Poor fit, major misalignment

Score: """

        try:
            if self.use_groq:
                response_content = await self._groq_call(prompt)
            else:
                response = await self.llm.ainvoke(prompt)
                response_content = response.content
                
            # Extract numeric score from response
            import re
            score_match = re.search(r'\b([0-9]{1,3})\b', response_content.strip())
            if score_match:
                score = int(score_match.group(1))
                score = max(0, min(100, score))  # Ensure score is between 0-100
            else:
                # Fallback scoring based on keyword analysis if AI fails
                score = self._fallback_experience_scoring(resume_text, experience_reqs)
                
            logger.info(f"Experience score calculated: {score}")
            return score
            
        except Exception as e:
            logger.error(f"Error calculating experience score: {e}")
            # Fallback to rule-based scoring
            return self._fallback_experience_scoring(resume_text, experience_reqs)
    
    def _fallback_experience_scoring(self, resume_text: str, experience_reqs: Dict[str, Any]) -> int:
        """
        Fallback rule-based experience scoring if AI fails.
        """
        logger.info("Using fallback experience scoring...")
        
        resume_lower = resume_text.lower()
        score = 0
        
        # Extract years from resume text
        import re
        year_patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s+)?experience',
            r'(\d+)\+?\s*years?\s*in',
            r'experience.*?(\d+)\+?\s*years?',
            r'(\d{4})\s*-\s*(?:present|current|\d{4})'  # Date ranges
        ]
        
        max_years = 0
        for pattern in year_patterns:
            matches = re.findall(pattern, resume_lower)
            for match in matches:
                try:
                    if len(match) == 4:  # Year format
                        years = 2024 - int(match)  # Approximate current year
                    else:
                        years = int(match)
                    max_years = max(max_years, years)
                except ValueError:
                    continue
        
        # Years scoring (40 points)
        required_years = experience_reqs.get('years_required', 0)
        if required_years > 0:
            if max_years >= required_years:
                score += 40
            elif max_years >= required_years * 0.7:
                score += 30
            elif max_years >= required_years * 0.5:
                score += 20
            else:
                score += 10
        else:
            score += 35  # No specific requirement
        
        # Relevant experience keywords (40 points)
        relevant_keywords = experience_reqs.get('relevant_experience', [])
        if relevant_keywords:
            matched_keywords = sum(1 for keyword in relevant_keywords 
                                 if keyword.lower() in resume_lower)
            score += int((matched_keywords / len(relevant_keywords)) * 40)
        else:
            score += 30  # Default if no specific keywords
        
        # Seniority indicators (20 points)
        seniority_keywords = [
            'senior', 'lead', 'principal', 'architect', 'manager', 'director',
            'head of', 'team lead', 'technical lead', 'project manager'
        ]
        seniority_found = sum(1 for keyword in seniority_keywords 
                            if keyword in resume_lower)
        score += min(20, seniority_found * 5)
        
        return min(100, score)

    async def generate_feedback(self, final_score: int, verdict: str, 
                               score_breakdown: Dict[str, Any], 
                               missing_skills: List[str],
                               job_requirements: Dict[str, Any]) -> str:
        """
        Generate personalized feedback using AI.
        """
        logger.info("Generating personalized feedback...")
        
        prompt = f"""Brief feedback for candidate:
Score: {final_score}/100 ({verdict})
Missing: {', '.join(missing_skills[:3])}
Advice in 2-3 sentences:"""

        try:
            if self.use_groq:
                response_content = await self._groq_call(prompt)
            else:
                response = await self.llm.ainvoke(prompt)
                response_content = response.content
                
            feedback = response_content.strip()
            logger.info("Feedback generated successfully")
            return feedback
        except Exception as e:
            logger.error(f"Error generating feedback: {e}")
            return "Thank you for your application. Please continue to develop your skills and experience."

# Global AI service instance
ai_service = AIService()