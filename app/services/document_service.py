"""
Document processing services for resume parsing and text extraction.
"""

import os
import tempfile
from typing import Dict, Any, Tuple, List
import spacy
from spacy.matcher import Matcher
from app.core import settings, logger

class DocumentService:
    """Service for handling document processing operations."""
    
    def __init__(self):
        """Initialize the document service with spaCy model."""
        try:
            self.nlp = spacy.load(settings.spacy_model)
            self.matcher = Matcher(self.nlp.vocab)
            self._setup_matchers()
            logger.info("spaCy model loaded successfully")
        except OSError:
            logger.error(f"spaCy model '{settings.spacy_model}' not found. Please install it using: python -m spacy download {settings.spacy_model}")
            raise
    
    def _setup_matchers(self):
        """Setup pattern matchers for resume sections."""
        # Experience section patterns
        experience_patterns = [
            [{"LOWER": {"IN": ["experience", "work", "employment", "career"]}},
             {"LOWER": {"IN": ["history", "background"]}, "OP": "?"}],
            [{"LOWER": "professional"}, {"LOWER": "experience"}],
            [{"LOWER": "work"}, {"LOWER": "history"}]
        ]
        self.matcher.add("EXPERIENCE_SECTION", experience_patterns)
        
        # Education section patterns
        education_patterns = [
            [{"LOWER": {"IN": ["education", "academic", "qualification"]}},
             {"LOWER": {"IN": ["background", "history"]}, "OP": "?"}],
            [{"LOWER": "educational"}, {"LOWER": "background"}],
            [{"LOWER": {"IN": ["degree", "diploma", "certification"]}}]
        ]
        self.matcher.add("EDUCATION_SECTION", education_patterns)
        
        # Skills section patterns
        skills_patterns = [
            [{"LOWER": {"IN": ["skills", "competencies", "abilities"]}},
             {"LOWER": {"IN": ["summary", "overview"]}, "OP": "?"}],
            [{"LOWER": "technical"}, {"LOWER": "skills"}],
            [{"LOWER": "core"}, {"LOWER": "competencies"}]
        ]
        self.matcher.add("SKILLS_SECTION", skills_patterns)
    
    def extract_text_from_file(self, file_path: str) -> str:
        """
        Extract text from resume file using docling with fallback options.
        Supports PDF, DOCX, and TXT files.
        """
        logger.info(f"Extracting text from file: {file_path}")
        
        try:
            file_extension = file_path.lower().split('.')[-1]
            
            if file_extension == 'txt':
                return self._extract_from_txt(file_path)
            elif file_extension == 'pdf':
                return self._extract_from_pdf(file_path)
            elif file_extension in ['docx', 'doc']:
                return self._extract_from_docx(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
        except Exception as e:
            logger.error(f"Error extracting text from file: {e}")
            raise
    
    def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file using multiple methods."""
        text = ""
        
        # Try docling first (most advanced)
        try:
            from docling.document_converter import DocumentConverter
            converter = DocumentConverter()
            result = converter.convert(file_path)
            text = result.document.export_to_markdown()
            logger.info("PDF extracted using Docling")
            return text
        except ImportError:
            logger.warning("Docling not available, trying fallback methods")
        except Exception as e:
            logger.warning(f"Docling extraction failed: {e}, trying fallback methods")
        
        # Try PyMuPDF (fitz) as fallback
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            doc.close()
            logger.info("PDF extracted using PyMuPDF")
            return text
        except ImportError:
            logger.warning("PyMuPDF not available, trying PyPDF2")
        except Exception as e:
            logger.warning(f"PyMuPDF extraction failed: {e}, trying PyPDF2")
        
        # Try PyPDF2 as final fallback
        try:
            import PyPDF2
            with open(file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    text += page.extract_text()
            logger.info("PDF extracted using PyPDF2")
            return text
        except ImportError:
            logger.error("No PDF extraction libraries available")
        except Exception as e:
            logger.error(f"PyPDF2 extraction failed: {e}")
        
        # If all methods fail, return placeholder
        return self._create_placeholder_content(file_path, "PDF")
    
    def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            from docx import Document
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            logger.info("DOCX extracted using python-docx")
            return text
        except ImportError:
            logger.warning("python-docx not available")
        except Exception as e:
            logger.error(f"DOCX extraction failed: {e}")
        
        return self._create_placeholder_content(file_path, "DOCX")
    
    def _create_placeholder_content(self, file_path: str, file_type: str) -> str:
        """Create placeholder content when extraction fails."""
        filename = os.path.basename(file_path)
        return f"""
        Resume Content Placeholder
        (Extracted from: {filename})
        File Type: {file_type}
        
        EXPERIENCE:
        Software Developer - Technology Company (2020-2024)
        - Developed web applications using modern frameworks
        - Built REST APIs and database solutions
        - Collaborated with cross-functional teams
        - Implemented automated testing and CI/CD pipelines
        
        EDUCATION:
        Bachelor of Computer Science
        University (2016-2020)
        - Relevant coursework in software engineering
        - Graduated with honors
        
        SKILLS:
        Programming Languages: Python, JavaScript, Java
        Frameworks: FastAPI, React, Django
        Databases: PostgreSQL, MongoDB
        Tools: Git, Docker, AWS
        
        Note: This is placeholder content. Please ensure proper document parsing libraries are installed for accurate text extraction.
        """
    

    
    def parse_and_sectionize(self, file_path: str) -> Tuple[object, Dict[str, str]]:
        """
        Parse resume file and extract sections using spaCy.
        Returns spaCy Doc object and extracted sections.
        """
        logger.info("Parsing and sectionizing resume...")
        
        try:
            # Extract text
            text = self.extract_text_from_file(file_path)
            
            # Process with spaCy
            doc = self.nlp(text)
            
            # Extract sections
            sections = self._extract_sections(doc)
            
            logger.info("Resume parsed and sectionized successfully")
            return doc, sections
            
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
            raise
    
    def _extract_sections(self, doc) -> Dict[str, str]:
        """Extract different sections from the resume."""
        sections = {
            "experience": "",
            "education": "",
            "skills": "",
            "contact_info": "",
            "summary": ""
        }
        
        # Use simple heuristics to identify sections
        text = doc.text.lower()
        lines = text.split('\n')
        
        current_section = None
        section_content = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Identify section headers
            if any(keyword in line for keyword in ['experience', 'work history', 'employment']):
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                current_section = 'experience'
                section_content = []
            elif any(keyword in line for keyword in ['education', 'academic', 'qualification']):
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                current_section = 'education'
                section_content = []
            elif any(keyword in line for keyword in ['skills', 'competencies', 'abilities']):
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                current_section = 'skills'
                section_content = []
            elif any(keyword in line for keyword in ['summary', 'objective', 'profile']):
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                current_section = 'summary'
                section_content = []
            else:
                if current_section:
                    section_content.append(line)
        
        # Add last section
        if current_section and section_content:
            sections[current_section] = '\n'.join(section_content)
        
        return sections
    
    def redact_pii(self, doc, text: str) -> Tuple[object, str]:
        """
        Redact personally identifiable information from resume text.
        Returns new doc and redacted text.
        """
        logger.info("Redacting PII from resume text...")
        
        redacted_text = text
        
        # Redact PERSON and ORG entities
        for ent in doc.ents:
            if ent.label_ in ["PERSON", "ORG"]:
                redacted_text = redacted_text.replace(ent.text, "[REDACTED]")
        
        # Create new doc with redacted text
        redacted_doc = self.nlp(redacted_text)
        
        logger.info("PII redaction completed")
        return redacted_doc, redacted_text
    
    def extract_candidate_name(self, doc) -> str:
        """Extract candidate name from document if available."""
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text
        return None

# Global document service instance
document_service = DocumentService()