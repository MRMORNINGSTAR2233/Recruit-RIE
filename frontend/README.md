# Resume Intelligence Engine - Frontend

A beautiful, modern Streamlit frontend for the AI-powered resume analysis system.

## 🌟 Features

### 🏠 Dashboard
- System health monitoring
- Quick access to all features
- Real-time status updates

### 👔 Recruiter Portal
- **Create Job Descriptions**: Define job requirements with AI assistance
- **Evaluate Resumes**: Upload and analyze candidate resumes against jobs
- **View Results**: Comprehensive analytics and candidate rankings

### 👤 Candidate Portal
- **Resume Validation**: Instant AI-powered resume analysis
- **Personalized Feedback**: Detailed improvement suggestions
- **Score Breakdown**: Skills, experience, and education analysis

### 📊 Analytics
- Score distribution charts
- Skills frequency analysis
- Performance metrics

### ⚙️ System Information
- Backend health status
- Configuration details
- Performance metrics

## 🚀 Quick Start

### Prerequisites
1. **Backend Running**: Make sure the FastAPI backend is running on `http://127.0.0.1:8000`
2. **Python Environment**: Python 3.8+ with virtual environment activated

### Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the Frontend**:
   
   **On macOS/Linux**:
   ```bash
   ./start.sh
   ```
   
   **On Windows**:
   ```cmd
   start.bat
   ```
   
   **Or manually**:
   ```bash
   streamlit run app.py --server.port=8501
   ```

3. **Access the App**:
   Open your browser and go to: `http://localhost:8501`

## 📱 User Interface

### Main Navigation
- **🏠 Dashboard**: Overview and system status
- **👔 Recruiter Portal**: Job creation and resume evaluation
- **👤 Candidate Portal**: Resume validation and feedback
- **📊 Analytics**: Data insights and visualizations
- **⚙️ System Info**: Technical details and health checks

### Key Features

#### For Recruiters
1. **Create Jobs**: Define job requirements and let AI extract key criteria
2. **Upload Resumes**: Drag-and-drop resume files (PDF, DOCX, TXT)
3. **Get Evaluations**: Detailed scoring and feedback for each candidate
4. **Bias-Free Option**: PII redaction for unbiased evaluations

#### For Candidates
1. **Quick Analysis**: Upload resume for instant feedback
2. **Target Job**: Provide job description for tailored advice
3. **Visual Scoring**: Interactive charts and metrics
4. **Actionable Feedback**: Specific improvement suggestions

## 🎨 Design Features

### Modern UI
- **Gradient Headers**: Beautiful color schemes
- **Card Components**: Clean, organized information display
- **Responsive Layout**: Works on desktop and mobile
- **Interactive Charts**: Plotly visualizations

### User Experience
- **Real-time Feedback**: Instant loading states and progress indicators
- **Error Handling**: Graceful error messages and recovery
- **API Integration**: Seamless backend communication
- **File Upload**: Drag-and-drop file handling

## 🔧 Configuration

### Backend Connection
The frontend connects to the backend at `http://127.0.0.1:8000` by default. 

To change this, modify the `API_BASE_URL` variable in `app.py`:
```python
API_BASE_URL = "http://your-backend-url:port"
```

### Customization

#### Colors and Styling
Modify the CSS in the `st.markdown()` sections of `app.py` to customize:
- Color schemes
- Card designs
- Layout spacing
- Typography

#### API Endpoints
The app connects to these backend endpoints:
- `GET /health` - System health check
- `POST /recruiter/job-descriptions` - Create job
- `GET /recruiter/jobs` - List jobs
- `POST /recruiter/resumes/{job_id}` - Evaluate resume
- `GET /recruiter/jobs/{job_id}/results` - Get job results
- `POST /candidate/validate-resume` - Validate resume

## 📊 Analytics Features

### Resume Scoring
- **Overall Score**: 0-100 rating system
- **Category Breakdown**: Skills, experience, education
- **Visual Gauges**: Interactive score displays

### Job Analysis
- **Candidate Rankings**: Sorted by match score
- **Requirements Extraction**: AI-parsed job criteria
- **Batch Processing**: Multiple resume evaluation

## 🔒 Privacy Features

### PII Protection
- **Bias-Free Mode**: Automatic PII redaction
- **Secure Processing**: No data storage on frontend
- **Backend Encryption**: Secure API communication

## 🐛 Troubleshooting

### Common Issues

1. **Backend Not Available**
   - Ensure FastAPI server is running: `python -m uvicorn app.main:app --reload --port 8000`
   - Check firewall settings
   - Verify port 8000 is not blocked

2. **File Upload Errors**
   - Supported formats: PDF, DOCX, TXT
   - Maximum file size: Check backend limits
   - Ensure files are not corrupted

3. **Slow Performance**
   - Check internet connection
   - Verify Groq AI API key is working
   - Monitor backend logs for errors

### Error Messages
- **API Connection Failed**: Backend server is down
- **File Processing Error**: Unsupported file format or corruption
- **Evaluation Failed**: AI service error or invalid data

## 🛠️ Development

### Project Structure
```
frontend/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── start.sh           # Unix startup script
├── start.bat          # Windows startup script
└── README.md          # This file
```

### Adding New Features

1. **New Pages**: Add functions and routing in `main()`
2. **API Endpoints**: Add request handlers for new backend features
3. **Visualizations**: Use Plotly for new chart types
4. **Styling**: Modify CSS in the style section

### Code Organization
- **Main Function**: App entry point and routing
- **Page Functions**: Individual page implementations
- **Utility Functions**: API calls and data processing
- **Display Functions**: Result formatting and visualization

## 📈 Performance

### Optimization Features
- **Groq AI**: Ultra-fast AI processing (~2-3 seconds)
- **Async Loading**: Non-blocking file uploads
- **Caching**: Streamlit session state management
- **Lightweight**: Minimal dependencies

### Monitoring
- **Health Checks**: Automatic backend connectivity testing
- **Error Tracking**: Comprehensive error handling
- **Performance Metrics**: Real-time system statistics

## 🎯 Future Enhancements

### Planned Features
- **User Authentication**: Login and session management
- **Data Persistence**: Resume and job history
- **Batch Processing**: Multiple file uploads
- **Advanced Analytics**: ML insights and trends
- **Export Features**: PDF reports and data export
- **API Documentation**: Interactive Swagger UI integration

### Contributing
1. Fork the repository
2. Create feature branch
3. Implement changes
4. Test thoroughly
5. Submit pull request

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review backend logs
3. Verify API connectivity
4. Check file format compatibility

---

**Built with ❤️ using Streamlit, Plotly, and modern web technologies**