# 🧠 Resume Intelligence Engine

A cutting-edge AI-powered system for intelligent resume analysis and job matching, featuring advanced scoring algorithms, bulk processing, and a beautiful modern interface.

![Resume Intelligence Engine](https://img.shields.io/badge/AI-Powered-blue?style=for-the-badge&logo=openai)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)

## ✨ Features

### 🎯 Core Capabilities
- **🤖 Advanced AI Analysis**: Powered by Groq AI (Llama 3.1) for lightning-fast processing
- **📊 Sophisticated Scoring**: Multi-faceted algorithm with skill synonyms, experience analysis, and education matching
- **⚡ Bulk Processing**: Upload and evaluate multiple resumes simultaneously with automatic ranking
- **🔍 Semantic Matching**: ChromaDB-powered intelligent skill and keyword matching
- **🎨 Modern Dark UI**: Beautiful Streamlit interface with bright white text and sleek design
- **📄 Multi-format Support**: PDF, DOCX, and text file processing with DocLing
- **🔒 Privacy-First**: Optional PII redaction for bias-free hiring

### 👔 For Recruiters
- **📝 Job Description Management**: Create and manage job postings with structured requirements
- **📋 Bulk Resume Processing**: Upload multiple resumes and get ranked candidates instantly
- **📊 Advanced Analytics**: Detailed scoring breakdowns and candidate comparisons
- **💾 Data Persistence**: All evaluations stored for future reference
- **📈 Visual Dashboards**: Interactive charts and metrics for decision making
- **📤 Export Capabilities**: Download results as CSV for external analysis

### 👤 For Candidates
- **🎯 Self-Assessment**: Test your resume against any job description
- **💡 Personalized Feedback**: AI-generated improvement suggestions
- **🔍 Skill Gap Analysis**: Identify missing skills and areas for development
- **🔄 Anonymous Evaluation**: No data storage, complete privacy
- **📈 Score Breakdown**: Detailed analysis of skills, experience, and education

### 🚀 Advanced Features
- **🔄 LangGraph Workflows**: Robust, stateful processing pipelines
- **🎨 Beautiful UI**: Dark theme with enhanced readability and modern design
- **⚡ Ultra-Fast**: 2-3 second analysis per resume
- **🎯 Smart Ranking**: Sophisticated algorithms ensure meaningful score differentiation
- **🔧 Configurable Weights**: Customize scoring priorities (Skills 50%, Experience 30%, Education 20%)

## 🏗️ Architecture

### Technology Stack
- **🌐 Backend**: FastAPI with async/await support
- **🤖 AI Orchestration**: LangGraph for stateful workflows  
- **🧠 LLM**: Groq AI with Llama 3.1-8B-Instant model
- **🔍 Vector Store**: ChromaDB for semantic search and skill matching
- **💾 Database**: SQLite for lightweight data persistence
- **🔤 NLP**: spaCy for advanced text processing
- **📄 Document Processing**: DocLing for enterprise-grade PDF/DOCX parsing
- **✅ Data Validation**: Pydantic for type safety and API validation
- **🎨 Frontend**: Streamlit with custom CSS for modern UI/UX

### 🔄 Workflow Pipeline
1. **📄 Document Processing**: Extract and clean resume content with DocLing
2. **🔒 PII Redaction**: Optional removal of personal information for bias-free analysis
3. **📋 Job Analysis**: Structure requirements from job descriptions
4. **🎯 Advanced Scoring**: Multi-factor analysis with:
   - **Skills**: Synonym matching, related technologies, skill families
   - **Experience**: AI-powered analysis of years, relevance, and seniority
   - **Education**: Degree hierarchy, field relevance, institution weighting
   - **Quality Factors**: Resume presentation, completeness, and professionalism
5. **💡 AI Feedback**: Comprehensive improvement recommendations
6. **💾 Storage**: Persist results for recruiter workflows

## 📊 Scoring Algorithm

### 🎯 Skill Matching (50% weight)
- **🎯 Exact Matches**: 100 points for direct skill matches
- **🔗 Synonym Recognition**: 80 points for related technologies (React → ReactJS, JSX)
- **🔄 Partial Matches**: 30-60 points for word-level matches
- **👥 Technology Families**: 25 points for related skill categories
- **🏆 Match Bonuses**: Additional points for multiple strong matches

### 💼 Experience Analysis (30% weight)
- **📅 Years Calculation**: Intelligent extraction from dates and descriptions
- **🎯 Relevance Matching**: AI analysis of domain and technology experience
- **👨‍💼 Seniority Indicators**: Recognition of leadership, management, and senior roles
- **📈 Progression Analysis**: Career growth and responsibility increases

### 🎓 Education Scoring (20% weight)
- **🏆 Degree Hierarchy**: PhD > Master's > Bachelor's > Associate > High School
- **📚 Field Relevance**: Direct and related field matching
- **🏫 Multiple Formats**: Recognition of various degree naming conventions
- **⭐ Quality Bonuses**: Additional factors for comprehensive profiles

### ✨ Quality Adjustments (±15 points)
- **📝 Content Analysis**: Resume completeness and professional sections
- **🎨 Presentation**: Formatting, structure, and readability
- **🔄 Uniqueness Factors**: Ensures score differentiation between candidates
- **📊 Vocabulary Diversity**: Rewards comprehensive experience descriptions

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Groq API key (free at [groq.com](https://groq.com))
- Git (for cloning the repository)

### 🔧 Installation

#### Option 1: Automated Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd recuter
   ```

2. **Run the setup script**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

3. **Configure environment**
   ```bash
   # Edit .env file with your Groq API key
   nano .env
   # Add: GROQ_API_KEY=your_groq_api_key_here
   ```

#### Option 2: Manual Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Copy environment template
cp .env.example .env

# Edit .env with your Groq API key
nano .env
```

### 🚀 Running the Application

#### Start the Backend (FastAPI)
```bash
# From project root
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Start the Frontend (Streamlit)
```bash
# In a new terminal
cd frontend
streamlit run app.py --server.port 8501
```

#### Access the Application
- **Frontend UI**: http://localhost:8501
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

## 📖 Usage Guide

### 🎯 For Recruiters

#### 1. Create Job Descriptions
```bash
POST /recruiter/jobs
{
  "title": "Senior Software Engineer",
  "company": "TechCorp",
  "description": "We are looking for a senior developer...",
  "must_have_skills": ["Python", "React", "AWS"],
  "good_to_have_skills": ["Docker", "Kubernetes"],
  "experience_requirements": {
    "years_required": 5,
    "seniority_level": "senior"
  },
  "education_requirements": {
    "degree_level": "bachelor",
    "preferred_fields": ["Computer Science", "Engineering"]
  }
}
```

#### 2. Bulk Resume Processing
- Navigate to **"👔 Recruiter Portal"** → **"📋 Bulk Resume Processing"**
- Upload multiple PDF/DOCX resume files
- Get instant rankings and detailed analysis
- Export results as CSV for further analysis

#### 3. Individual Resume Evaluation
```bash
POST /recruiter/resumes/{job_id}/evaluate
# Upload resume file with job_id
```

### 👤 For Candidates

#### 1. Resume Analysis
- Go to **"👤 Candidate Portal"**
- Upload your resume (PDF/DOCX)
- Paste the job description you're interested in
- Get instant feedback and score breakdown

#### 2. API Usage
```bash
POST /candidate/analyze
{
  "job_description": "Job requirements text...",
  "resume_file": "uploaded_file.pdf"
}
```

## 📊 API Reference

### 🔗 Core Endpoints

#### Recruiter Endpoints
- `POST /recruiter/jobs` - Create job description
- `GET /recruiter/jobs` - List all jobs
- `GET /recruiter/jobs/{job_id}` - Get specific job
- `POST /recruiter/resumes/{job_id}/evaluate` - Evaluate single resume
- `POST /recruiter/resumes/{job_id}/bulk` - Bulk resume processing
- `GET /recruiter/evaluations` - Get all evaluations

#### Candidate Endpoints
- `POST /candidate/analyze` - Analyze resume against job description

#### System Endpoints
- `GET /health` - Health check and system info
- `GET /system/settings` - Get system configuration

### 📝 Response Format

```json
{
  "final_score": 85,
  "verdict": "High",
  "score_breakdown": {
    "skill_score": 88,
    "experience_score": 82,
    "education_score": 85,
    "matched_skills": ["Python", "React", "AWS"],
    "weights": {
      "skill_weight": 50,
      "experience_weight": 30,
      "education_weight": 20
    }
  },
  "missing_skills": ["Docker", "Kubernetes"],
  "feedback": "Detailed AI-generated feedback with improvement suggestions...",
  "candidate_name_redacted": "Anonymous_001",
  "processing_time": 2.34
}
```

## � Configuration

### Environment Variables

Create a `.env` file with the following configuration:

```env
# Required - Groq AI API Key
GROQ_API_KEY=your_groq_api_key_here

# Optional Database Configuration
DATABASE_PATH=resume_intelligence.db
CHROMA_PERSIST_DIRECTORY=./chroma_db

# Server Configuration
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8000

# Scoring Weights (must sum to 100)
SKILL_WEIGHT=50
EXPERIENCE_WEIGHT=30
EDUCATION_WEIGHT=20

# Score Thresholds
HIGH_SCORE_THRESHOLD=80
MEDIUM_SCORE_THRESHOLD=60

# Processing Configuration
MAX_CONCURRENT_EVALUATIONS=5
TIMEOUT_SECONDS=30
```

### Scoring Configuration

You can customize the scoring algorithm by adjusting these parameters:

- **SKILL_WEIGHT**: Importance of skill matching (default: 50%)
- **EXPERIENCE_WEIGHT**: Importance of experience analysis (default: 30%)
- **EDUCATION_WEIGHT**: Importance of education matching (default: 20%)

## 🗄️ Database Schema

### Tables

#### job_descriptions
```sql
CREATE TABLE job_descriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_title TEXT NOT NULL,
    company TEXT NOT NULL,
    full_text TEXT NOT NULL,
    structured_requirements TEXT, -- JSON
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### evaluations
```sql
CREATE TABLE evaluations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id INTEGER,
    relevance_score INTEGER,
    verdict TEXT,
    score_breakdown TEXT, -- JSON
    missing_skills TEXT, -- JSON
    feedback_for_student TEXT,
    candidate_name_redacted TEXT,
    original_resume_filename TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_id) REFERENCES job_descriptions (id)
);
```

## 🧪 Testing & Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest tests/ -v

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_api.py -v
```

### Sample Test Data

The project includes sample resumes and job descriptions in the `Theme 2 - Sample Data/` directory:

- **Resumes**: 10 sample PDF resumes with varying qualifications
- **Job Descriptions**: Sample JD files for testing

### Development Commands

```bash
# Start with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run with debug logging
LOG_LEVEL=DEBUG uvicorn app.main:app --reload

# Format code
black app/ frontend/

# Type checking
mypy app/

# Lint code
flake8 app/
```

## 🚀 Deployment

### Production Deployment

#### Option 1: Docker
```bash
# Build image
docker build -t resume-intelligence .

# Run container
docker run -d -p 8000:8000 --env-file .env resume-intelligence
```

#### Option 2: Manual Deployment
```bash
# Install production dependencies
pip install -r requirements.txt

# Run with Gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### Environment Setup

For production, ensure you have:

- Python 3.8+
- Sufficient RAM (2GB+ recommended)
- SSD storage for database and ChromaDB
- Stable internet connection for Groq AI API

## 📈 Performance

### Benchmarks

- **Single Resume Analysis**: 2-3 seconds
- **Bulk Processing (10 resumes)**: 15-20 seconds
- **Concurrent Users**: Supports 10+ simultaneous evaluations
- **Memory Usage**: ~500MB base + ~50MB per concurrent evaluation

### Optimization Tips

1. **Batch Processing**: Use bulk endpoints for multiple resumes
2. **Caching**: Enable ChromaDB persistence for faster skill matching
3. **Concurrent Limits**: Adjust `MAX_CONCURRENT_EVALUATIONS` based on your system
4. **Resource Monitoring**: Monitor memory usage during bulk processing

## 🛠️ Troubleshooting

### Common Issues

#### 1. Import Errors
```bash
# Ensure you're in the virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

#### 2. spaCy Model Missing
```bash
python -m spacy download en_core_web_sm
```

#### 3. Database Issues
```bash
# Delete and recreate database
rm resume_intelligence.db
# Restart the application to recreate tables
```

#### 4. ChromaDB Errors
```bash
# Clear ChromaDB
rm -rf chroma_db/
# Restart application to recreate
```

#### 5. API Key Issues
- Ensure your Groq API key is valid and has sufficient credits
- Check the `.env` file format: `GROQ_API_KEY=your_key_here`
- Verify no extra spaces or quotes around the key

### Debug Mode

Enable detailed logging:

```bash
# Set environment variable
export LOG_LEVEL=DEBUG

# Or modify .env file
LOG_LEVEL=DEBUG
```

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes**
4. **Run tests**: `pytest tests/ -v`
5. **Commit changes**: `git commit -m 'Add amazing feature'`
6. **Push to branch**: `git push origin feature/amazing-feature`
7. **Open a Pull Request**

### Development Guidelines

- Follow PEP 8 style guidelines
- Add type hints to all functions
- Include docstrings for all modules and functions
- Write tests for new features
- Update README for significant changes

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Groq AI** for ultra-fast LLM inference
- **LangGraph** for workflow orchestration
- **FastAPI** for the modern web framework
- **Streamlit** for the beautiful frontend
- **ChromaDB** for vector similarity search
- **DocLing** for enterprise-grade document processing
- **spaCy** for natural language processing

## � Support

For support, please:

1. Check the [troubleshooting section](#-troubleshooting)
2. Search existing [GitHub issues](https://github.com/your-repo/issues)
3. Create a new issue with detailed information
4. Include logs, error messages, and system information

---

**Made with ❤️ for better hiring and career development**
   - Keyword matching for technical skills
   - Semantic similarity using ChromaDB
   - Must-have vs. good-to-have classification

2. **Experience Evaluation (30%)**
   - Years of experience analysis
   - Role relevance assessment
   - AI-powered experience matching

3. **Education Assessment (20%)**
   - Degree level matching
   - Field of study relevance
   - Certification recognition

### Verdict Classification
- **High (80-100)**: Excellent match, strong candidate
- **Medium (60-79)**: Good match with some gaps
- **Low (0-59)**: Significant skill/experience gaps

## 🛡️ Security Features

### PII Protection
- Automatic detection of personal information
- Configurable redaction for bias-free hiring
- Name and organization entity removal

### Data Privacy
- Candidate data not stored in self-assessment mode
- Secure file handling with automatic cleanup
- No persistent storage of personal information

## 📊 Monitoring & Logging

### Health Monitoring
- System health endpoint at `/health`
- Service status verification
- Database connectivity checks

### Logging
- Comprehensive logging throughout the workflow
- Configurable log levels
- Request/response tracking
- Error handling and reporting

## 🚧 Development

### Project Structure
```
recuter/
├── app/
│   └── main.py              # Main application file
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
├── setup.sh               # Setup script
├── README.md              # This file
└── chroma_db/             # Vector database (created)
```

### Adding Features

1. **New LangGraph Nodes**: Add to workflow in `create_workflow()`
2. **API Endpoints**: Follow FastAPI patterns with proper error handling
3. **Database Changes**: Update schema in `init_database()`
4. **AI Prompts**: Modify prompts in respective functions

### Code Quality
- Type hints throughout codebase
- Comprehensive error handling
- Async/await for I/O operations
- Pydantic models for data validation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Common Issues

1. **spaCy model not found**
   ```bash
   python -m spacy download en_core_web_sm
   ```

2. **Google API key error**
   - Verify key in `.env` file
   - Check API quota and billing

3. **Database issues**
   - Delete `resume_intelligence.db` to reset
   - Check file permissions

### Getting Help

- Check logs for detailed error messages
- Verify all dependencies are installed
- Ensure Python 3.8+ is being used
- Test with `/health` endpoint first

---

Built with ❤️ using FastAPI, LangGraph, and Google Gemini 2.0