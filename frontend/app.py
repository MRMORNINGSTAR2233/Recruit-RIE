"""
Resume Intelligence Engine - Streamlit Frontend
==============================================

A beautiful, modern frontend for the AI-powered resume analysis system.
"""

import streamlit as st
import requests
import json
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Configure page
st.set_page_config(
    page_title="Resume Intelligence Engine",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling and white text visibility
st.markdown("""
<style>
    /* Import Google Fonts for better readability */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Dark theme with white text everywhere */
    *, *::before, *::after {
        color: #ffffff !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    }
    
    /* Main content area - dark background */
    .main .block-container {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
    }
    
    /* All text elements - bright white */
    .stMarkdown, .stMarkdown *, .stText, .stText *, 
    p, span, div, h1, h2, h3, h4, h5, h6,
    .stMarkdown p, .stMarkdown div, .stMarkdown span,
    [data-testid="stMarkdownContainer"] *,
    .element-container * {
        color: #ffffff !important;
        font-weight: 500 !important;
    }
    
    /* Headers - bright white and bold */
    h1, h2, h3, h4, h5, h6,
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, 
    .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
        color: #ffffff !important;
        font-weight: 700 !important;
        text-shadow: 0 0 10px rgba(255, 255, 255, 0.3) !important;
    }
    
    /* Streamlit specific components */
    .stSelectbox label, .stTextInput label, .stTextArea label, 
    .stFileUploader label, .stButton label,
    .stRadio label, .stCheckbox label,
    [data-testid="stWidgetLabel"] {
        color: #ffffff !important;
        font-weight: 600 !important;
        font-size: 16px !important;
    }
    
    /* Sidebar text - bright white */
    .css-1d391kg, .css-1d391kg *,
    .sidebar .sidebar-content,
    .sidebar .sidebar-content * {
        color: #ffffff !important;
        font-weight: 500 !important;
        background-color: #2d2d2d !important;
    }
    
    /* Expander content - dark background with white text */
    .streamlit-expanderContent,
    .streamlit-expanderContent *,
    .streamlit-expanderHeader,
    .streamlit-expanderHeader * {
        background-color: #2d2d2d !important;
        color: #ffffff !important;
        font-weight: 500 !important;
    }
    
    /* Metrics - dark cards with white text */
    div[data-testid="metric-container"],
    div[data-testid="metric-container"] *,
    div[data-testid="metric-container"] label,
    div[data-testid="metric-container"] [data-testid="metric-value"] {
        background-color: #2d2d2d !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        border: 2px solid #667eea !important;
        border-radius: 8px !important;
        padding: 1rem !important;
    }
    
    /* Text areas and inputs - dark with white text */
    .stTextArea textarea,
    .stTextInput input,
    .stSelectbox select {
        color: #ffffff !important;
        background-color: #2d2d2d !important;
        border: 2px solid #667eea !important;
        font-weight: 500 !important;
    }
    
    /* DataFrames and tables - dark theme */
    .stDataFrame,
    .stDataFrame *,
    .stDataFrame table,
    .stDataFrame table th,
    .stDataFrame table td {
        color: #ffffff !important;
        background-color: #2d2d2d !important;
        font-weight: 500 !important;
    }
    
    .stDataFrame table th {
        background-color: #1a1a1a !important;
        font-weight: 700 !important;
        border-bottom: 2px solid #667eea !important;
    }
    
    /* Custom boxes with white text on dark backgrounds */
    .success-box {
        background: #1e4620 !important;
        border: 2px solid #22c55e !important;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(34, 197, 94, 0.3);
    }
    
    .success-box * {
        color: #ffffff !important;
        font-weight: 500 !important;
        line-height: 1.6;
    }
    
    .warning-box {
        background: #451a03 !important;
        border: 2px solid #f59e0b !important;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(245, 158, 11, 0.3);
    }
    
    .warning-box * {
        color: #ffffff !important;
        font-weight: 500 !important;
        line-height: 1.6;
    }
    
    .error-box {
        background: #450a0a !important;
        border: 2px solid #ef4444 !important;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(239, 68, 68, 0.3);
    }
    
    .error-box * {
        color: #ffffff !important;
        font-weight: 500 !important;
        line-height: 1.6;
    }
    
    .metric-card {
        background: #2d2d2d !important;
        padding: 1.5rem;
        border-radius: 12px;
        border: 2px solid #667eea !important;
        margin: 0.5rem 0;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    .metric-card * {
        color: #ffffff !important;
        font-weight: 500 !important;
    }
    
    /* Tabs - white text */
    .stTabs [data-baseweb="tab-list"] button,
    .stTabs [data-baseweb="tab-list"] button * {
        color: #ffffff !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        background-color: #2d2d2d !important;
    }
    
    .stTabs [data-baseweb="tab-list"] button[aria-selected="true"],
    .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] * {
        color: #667eea !important;
        font-weight: 700 !important;
        background-color: #1a1a1a !important;
    }
    
    /* Buttons */
    .stButton button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 6px;
        font-weight: 600 !important;
        font-size: 16px !important;
        padding: 0.75rem 1.5rem !important;
        transition: all 0.2s;
    }
    
    .stButton button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Progress bars */
    .stProgress .st-bq {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%) !important;
    }
    
    /* JSON display - dark theme */
    .stJson {
        color: #ffffff !important;
        background-color: #2d2d2d !important;
    }
    
    /* Code blocks - dark theme */
    .stCode {
        color: #ffffff !important;
        background-color: #1a1a1a !important;
    }
    
    /* Override Streamlit's default app background */
    .stApp {
        background-color: #1a1a1a !important;
    }
    
    /* Force all paragraph text to be white */
    p, span, div {
        color: #ffffff !important;
    }
    
    /* Override any remaining dark text */
    [style*="color: rgb(49, 51, 63)"],
    [style*="color: #31333f"],
    [style*="color: rgb(38, 39, 48)"],
    [style*="color: #262730"],
    [style*="color: rgb(0, 0, 0)"],
    [style*="color: #000000"] {
        color: #ffffff !important;
    }
    
    /* Ensure file uploader text is white */
    .stFileUploader * {
        color: #ffffff !important;
    }
    
    /* Selectbox dropdown styling */
    .stSelectbox > div > div {
        background-color: #2d2d2d !important;
        color: #ffffff !important;
    }
</style>""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://127.0.0.1:8000"

def check_api_health():
    """Check if the backend API is running."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def main():
    """Main application function."""
    
    # Header
    st.markdown("""
    <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                padding: 2rem; 
                border-radius: 10px; 
                color: white; 
                text-align: center; 
                margin-bottom: 2rem;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
        <h1 style="margin: 0; font-size: 2.5rem;">🧠 Resume Intelligence Engine</h1>
        <p style="margin: 0.5rem 0 0 0; font-size: 1.2rem; opacity: 0.9;">AI-Powered Resume Analysis & Job Matching System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check API health
    if not check_api_health():
        st.markdown("""
        <div class="error-box">
            <h4>⚠️ Backend API Not Available</h4>
            <p>Please ensure the FastAPI server is running on <code>http://127.0.0.1:8000</code></p>
            <p>Run: <code>python -m uvicorn app.main:app --reload --port 8000</code></p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Sidebar navigation
    st.sidebar.title("🎯 Navigation")
    
    # Initialize session state for page if not exists
    if 'page' not in st.session_state:
        st.session_state.page = "🏠 Dashboard"
    
    page = st.sidebar.selectbox(
        "Choose a page:",
        ["🏠 Dashboard", "👔 Recruiter Portal", "👤 Candidate Portal", "📊 Analytics", "⚙️ System Info"],
        index=["🏠 Dashboard", "👔 Recruiter Portal", "👤 Candidate Portal", "📊 Analytics", "⚙️ System Info"].index(st.session_state.page)
    )
    
    # Update session state
    st.session_state.page = page
    
    # Route to pages
    if st.session_state.page == "🏠 Dashboard":
        show_dashboard()
    elif st.session_state.page == "👔 Recruiter Portal":
        show_recruiter_portal()
    elif st.session_state.page == "👤 Candidate Portal":
        show_candidate_portal()
    elif st.session_state.page == "📊 Analytics":
        show_analytics()
    elif st.session_state.page == "⚙️ System Info":
        show_system_info()

def show_dashboard():
    """Show the main dashboard."""
    st.markdown("### 🎯 Welcome to Resume Intelligence Engine")
    st.markdown("Choose your role and get started with AI-powered resume analysis!")
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 👔 For Recruiters")
        st.markdown("""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    color: white; 
                    padding: 1.5rem; 
                    border-radius: 10px; 
                    margin: 1rem 0;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
            <p style="margin: 0; font-size: 1.1rem; line-height: 1.4;">
                <strong>Create job descriptions</strong> and evaluate candidate resumes with AI-powered matching.
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚀 Go to Recruiter Portal", key="recruiter_btn", use_container_width=True):
            st.session_state.page = "👔 Recruiter Portal"
            st.rerun()
    
    with col2:
        st.markdown("#### 👤 For Candidates")
        st.markdown("""
        <div style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); 
                    color: white; 
                    padding: 1.5rem; 
                    border-radius: 10px; 
                    margin: 1rem 0;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
            <p style="margin: 0; font-size: 1.1rem; line-height: 1.4;">
                <strong>Get instant feedback</strong> on your resume and improve your chances of landing jobs.
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📝 Analyze My Resume", key="candidate_btn", use_container_width=True):
            st.session_state.page = "👤 Candidate Portal"
            st.rerun()
    
    with col3:
        st.markdown("#### 🚀 AI-Powered")
        st.markdown("""
        <div style="background: linear-gradient(135deg, #ff6b6b 0%, #feca57 100%); 
                    color: white; 
                    padding: 1.5rem; 
                    border-radius: 10px; 
                    margin: 1rem 0;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
            <p style="margin: 0; font-size: 1.1rem; line-height: 1.4;">
                <strong>Lightning-fast analysis</strong> using Groq AI and advanced document processing.
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("📊 View Analytics", key="analytics_btn", use_container_width=True):
            st.session_state.page = "📊 Analytics"
            st.rerun()
    
    st.markdown("---")
    
    # Feature showcase
    st.markdown("### ✨ Key Features")
    
    feature_col1, feature_col2, feature_col3, feature_col4 = st.columns(4)
    
    with feature_col1:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: #2d2d2d; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.3); border: 2px solid #667eea;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">⚡</div>
            <h4 style="color: #ffffff !important; margin-bottom: 0.5rem; font-weight: 700 !important; font-size: 18px !important;">Ultra-Fast</h4>
            <p style="color: #ffffff !important; margin: 0; font-weight: 500 !important; font-size: 16px !important;">2-3 second AI analysis</p>
        </div>
        """, unsafe_allow_html=True)
    
    with feature_col2:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: #2d2d2d; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.3); border: 2px solid #22c55e;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🔒</div>
            <h4 style="color: #ffffff !important; margin-bottom: 0.5rem; font-weight: 700 !important; font-size: 18px !important;">Bias-Free</h4>
            <p style="color: #ffffff !important; margin: 0; font-weight: 500 !important; font-size: 16px !important;">PII redaction available</p>
        </div>
        """, unsafe_allow_html=True)
    
    with feature_col3:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: #2d2d2d; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.3); border: 2px solid #f59e0b;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📊</div>
            <h4 style="color: #ffffff !important; margin-bottom: 0.5rem; font-weight: 700 !important; font-size: 18px !important;">Smart Scoring</h4>
            <p style="color: #ffffff !important; margin: 0; font-weight: 500 !important; font-size: 16px !important;">0-100 detailed ratings</p>
        </div>
        """, unsafe_allow_html=True)
    
    with feature_col4:
        st.markdown("""
        <div style="text-align: center; padding: 1.5rem; background: #2d2d2d; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.3); border: 2px solid #ef4444;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🎯</div>
            <h4 style="color: #ffffff !important; margin-bottom: 0.5rem; font-weight: 700 !important; font-size: 18px !important;">AI-Powered</h4>
            <p style="color: #ffffff !important; margin: 0; font-weight: 500 !important; font-size: 16px !important;">Groq & LangGraph</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick stats
    try:
        health_response = requests.get(f"{API_BASE_URL}/health")
        if health_response.status_code == 200:
            health_data = health_response.json()
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("### 📈 System Status")
                st.success("✅ System Healthy")
                st.info(f"🕐 Last Check: {health_data['timestamp']}")
                st.info(f"📱 Version: {health_data['version']}")
            
            with col2:
                st.markdown("### 🔧 Services Status")
                services = health_data['services']
                for service, status in services.items():
                    if status == "connected" or status == "initialized" or status == "loaded" or status == "compiled":
                        st.success(f"✅ {service.title()}: {status}")
                    else:
                        st.error(f"❌ {service.title()}: {status}")
    except:
        st.error("Failed to fetch system status")

def show_recruiter_portal():
    """Show the recruiter portal."""
    st.header("👔 Recruiter Portal")
    
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Create Job", "📋 Evaluate Resume", "📦 Bulk Process Resumes", "📊 View Results"])
    
    with tab1:
        st.subheader("Create Job Description")
        
        # Input method selection
        input_method = st.radio(
            "Choose input method:",
            ["📝 Manual Entry", "📄 Upload JD File"],
            horizontal=True
        )
        
        # File upload outside form to maintain state
        uploaded_jd_file = None
        if input_method == "📄 Upload JD File":
            uploaded_jd_file = st.file_uploader(
                "Upload Job Description File",
                type=['pdf', 'docx', 'txt'],
                help="Upload a PDF, DOCX, or TXT file containing the job description",
                key="jd_file_uploader"
            )
            
            if uploaded_jd_file:
                st.success(f"✅ File uploaded: {uploaded_jd_file.name} ({uploaded_jd_file.size} bytes)")
        
        with st.form("job_form"):
            job_title = st.text_input("Job Title", placeholder="e.g., Senior Data Analyst")
            company = st.text_input("Company Name", placeholder="e.g., TechCorp Inc.")
            
            job_description = ""
            
            if input_method == "📝 Manual Entry":
                job_description = st.text_area(
                    "Job Description", 
                    placeholder="Enter the full job description including requirements, responsibilities, and qualifications...",
                    height=200
                )
            else:
                # Show file status in form
                if uploaded_jd_file:
                    st.info(f"📄 File ready for upload: {uploaded_jd_file.name}")
                else:
                    st.warning("⚠️ Please upload a job description file above")
                
                # Still allow manual input as backup/supplement
                job_description = st.text_area(
                    "Additional Job Details (Optional)", 
                    placeholder="Add any additional information or edit extracted content here...",
                    height=100
                )
            
            submitted = st.form_submit_button("🚀 Create Job", type="primary")
            
            if submitted and job_title and company:
                # Validate input
                if input_method == "📝 Manual Entry" and not job_description.strip():
                    st.error("Please enter a job description or upload a file.")
                elif input_method == "📄 Upload JD File" and not uploaded_jd_file:
                    st.error("Please upload a job description file.")
                else:
                    with st.spinner("Creating job description..."):
                        try:
                            if input_method == "📝 Manual Entry":
                                # Manual entry - use existing API
                                response = requests.post(
                                    f"{API_BASE_URL}/recruiter/job-descriptions",
                                    json={
                                        "job_title": job_title,
                                        "company": company,
                                        "job_description": job_description
                                    }
                                )
                            else:
                                # File upload - use new file upload API
                                try:
                                    # Reset file pointer to beginning and read content
                                    uploaded_jd_file.seek(0)
                                    file_content = uploaded_jd_file.read()
                                    
                                    # Debug information
                                    st.info(f"📄 Processing file: {uploaded_jd_file.name} ({len(file_content)} bytes, type: {uploaded_jd_file.type})")
                                    
                                    # Create proper file tuple for requests
                                    files = {"jd_file": (uploaded_jd_file.name, file_content, uploaded_jd_file.type or "application/octet-stream")}
                                    data = {
                                        "job_title": job_title,
                                        "company": company,
                                        "additional_details": job_description or ""
                                    }
                                    
                                    st.info(f"🚀 Sending request to: {API_BASE_URL}/recruiter/job-descriptions/upload")
                                    
                                    response = requests.post(
                                        f"{API_BASE_URL}/recruiter/job-descriptions/upload",
                                        files=files,
                                        data=data,
                                        timeout=30,
                                        headers={
                                            'Accept': 'application/json',
                                        }
                                    )
                                    
                                except Exception as file_error:
                                    st.error(f"❌ File processing error: {str(file_error)}")
                                    return
                            
                            if response.status_code == 200:
                                result = response.json()
                                st.markdown(f"""
                                <div class="success-box">
                                    <h4>✅ Job Created Successfully!</h4>
                                    <p><strong>Job ID:</strong> {result['job_id']}</p>
                                    <p><strong>Title:</strong> {result['job_title']}</p>
                                    <p><strong>Company:</strong> {result['company']}</p>
                                </div>
                                """, unsafe_allow_html=True)
                                
                                # Show structured requirements
                                if result.get('structured_requirements'):
                                    st.subheader("🎯 Extracted Requirements")
                                    reqs = result['structured_requirements']
                                    
                                    col1, col2 = st.columns(2)
                                    with col1:
                                        if reqs.get('must_have_skills'):
                                            st.write("**Must-Have Skills:**")
                                            for skill in reqs['must_have_skills']:
                                                st.write(f"• {skill}")
                                    
                                    with col2:
                                        exp_reqs = reqs.get('experience_requirements', {})
                                        if exp_reqs.get('years_required'):
                                            st.write(f"**Experience Required:** {exp_reqs['years_required']} years")
                            else:
                                st.error(f"Failed to create job (Status: {response.status_code})")
                                st.error(f"Error details: {response.text}")
                                st.error(f"Request URL: {API_BASE_URL}/recruiter/job-descriptions/upload")
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                            import traceback
                            st.error(f"Traceback: {traceback.format_exc()}")
    
    with tab2:
        st.subheader("Evaluate Resume Against Job")
        
        # Get available jobs
        try:
            jobs_response = requests.get(f"{API_BASE_URL}/recruiter/jobs")
            if jobs_response.status_code == 200:
                jobs = jobs_response.json()
                if jobs:
                    job_options = {f"{job['job_title']} at {job['company']} (ID: {job['id']})": job['id'] for job in jobs}
                    selected_job = st.selectbox("Select Job", options=list(job_options.keys()))
                    job_id = job_options[selected_job]
                    
                    uploaded_file = st.file_uploader(
                        "Upload Resume",
                        type=['pdf', 'docx', 'txt'],
                        help="Upload a resume file for evaluation"
                    )
                    
                    bias_free = st.checkbox("🔒 Bias-Free Evaluation (PII Redacted)", help="Remove personal information for unbiased evaluation")
                    
                    if st.button("🔍 Evaluate Resume", type="primary") and uploaded_file:
                        with st.spinner("Analyzing resume..."):
                            try:
                                files = {"resume_file": uploaded_file}
                                data = {"bias_free": bias_free}
                                
                                response = requests.post(
                                    f"{API_BASE_URL}/recruiter/resumes/{job_id}",
                                    files=files,
                                    data=data
                                )
                                
                                if response.status_code == 200:
                                    result = response.json()
                                    display_evaluation_results(result)
                                else:
                                    st.error(f"Evaluation failed: {response.text}")
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
                else:
                    st.warning("No jobs found. Please create a job first.")
            else:
                st.error("Failed to fetch jobs")
        except Exception as e:
            st.error(f"Error fetching jobs: {str(e)}")
    
    with tab3:
        st.subheader("📦 Bulk Resume Processing")
        st.markdown("""
        <div style="background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                    padding: 1rem; 
                    border-radius: 10px; 
                    color: white; 
                    margin-bottom: 1rem;">
            <h4 style="margin: 0;">🚀 Process Multiple Resumes at Once</h4>
            <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Upload multiple resumes and get them automatically ranked against a job description!</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Get available jobs
        try:
            jobs_response = requests.get(f"{API_BASE_URL}/recruiter/jobs")
            if jobs_response.status_code == 200:
                jobs = jobs_response.json()
                if jobs:
                    job_options = {f"{job['job_title']} at {job['company']} (ID: {job['id']})": job['id'] for job in jobs}
                    selected_job = st.selectbox("🎯 Select Target Job", options=list(job_options.keys()), key="bulk_job_select")
                    job_id = job_options[selected_job]
                    
                    st.markdown("---")
                    
                    # File upload for multiple resumes
                    uploaded_files = st.file_uploader(
                        "📁 Upload Resume Files (Multiple Selection Allowed)",
                        type=['pdf', 'docx', 'txt'],
                        help="Select multiple resume files to process in bulk (Max: 50 files)",
                        accept_multiple_files=True,
                        key="bulk_resume_uploader"
                    )
                    
                    if uploaded_files:
                        st.success(f"✅ {len(uploaded_files)} files selected for processing")
                        
                        # Show file list
                        with st.expander("📋 View Selected Files", expanded=True):
                            for i, file in enumerate(uploaded_files, 1):
                                st.write(f"{i}. {file.name} ({file.size} bytes)")
                        
                        if len(uploaded_files) > 50:
                            st.error("❌ Too many files! Maximum 50 resumes allowed per batch.")
                        else:
                            bias_free = st.checkbox("🔒 Bias-Free Evaluation (PII Redacted)", 
                                                  help="Remove personal information for unbiased evaluation", 
                                                  key="bulk_bias_free")
                            
                            col1, col2 = st.columns([1, 1])
                            with col1:
                                process_button = st.button("🚀 Process All Resumes", type="primary", key="bulk_process_btn")
                            with col2:
                                st.info(f"📊 Will process {len(uploaded_files)} resumes")
                            
                            if process_button:
                                process_bulk_resumes(job_id, uploaded_files, bias_free)
                    else:
                        st.info("👆 Select multiple resume files above to get started")
                        
                        # Show example of bulk processing benefits
                        st.markdown("""
                        ### 🎯 Why Use Bulk Processing?
                        
                        📈 **Efficient Screening**: Process dozens of resumes in minutes  
                        🏆 **Automatic Ranking**: Get candidates sorted by match score  
                        ⚡ **Time Saving**: No need to upload files one by one  
                        📊 **Comparative Analysis**: See all candidates side-by-side  
                        🎯 **Best Match First**: Top candidates highlighted automatically  
                        """)
                else:
                    st.warning("No jobs found. Please create a job first.")
            else:
                st.error("Failed to fetch jobs")
        except Exception as e:
            st.error(f"Error fetching jobs: {str(e)}")
    
    with tab4:
        st.subheader("View Job Results")
        
        try:
            jobs_response = requests.get(f"{API_BASE_URL}/recruiter/jobs")
            if jobs_response.status_code == 200:
                jobs = jobs_response.json()
                if jobs:
                    job_options = {f"{job['job_title']} at {job['company']} (ID: {job['id']})": job['id'] for job in jobs}
                    selected_job = st.selectbox("Select Job to View Results", options=list(job_options.keys()))
                    job_id = job_options[selected_job]
                    
                    if st.button("📊 Load Results"):
                        try:
                            response = requests.get(f"{API_BASE_URL}/recruiter/jobs/{job_id}/results")
                            if response.status_code == 200:
                                results = response.json()
                                display_job_results(results)
                            else:
                                st.error("No results found for this job")
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
        except Exception as e:
            st.error(f"Error: {str(e)}")

def show_candidate_portal():
    """Show the candidate portal."""
    st.header("👤 Candidate Portal")
    
    st.markdown("""
    ### 🎯 Quick Resume Validation
    Get instant feedback on your resume without creating an account!
    """)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Upload Your Resume",
            type=['pdf', 'docx', 'txt'],
            help="Upload your resume for instant AI-powered analysis"
        )
        
        # Job selection dropdown
        st.markdown("#### 🎯 Target Job (Optional)")
        job_selection_type = st.radio(
            "Choose how to specify the target job:",
            ["📋 Select from Available Jobs", "📝 Manual Job Description"],
            horizontal=True
        )
        
        selected_job_id = None
        job_description = ""
        
        if job_selection_type == "📋 Select from Available Jobs":
            try:
                jobs_response = requests.get(f"{API_BASE_URL}/recruiter/jobs")
                if jobs_response.status_code == 200:
                    jobs = jobs_response.json()
                    if jobs:
                        job_options = ["General Analysis (No specific job)"] + [
                            f"{job['job_title']} at {job['company']} (ID: {job['id']})" 
                            for job in jobs
                        ]
                        selected_option = st.selectbox(
                            "Select a job to tailor your analysis:",
                            options=job_options
                        )
                        
                        if selected_option != "General Analysis (No specific job)":
                            # Extract job ID from the selected option
                            selected_job_id = int(selected_option.split("ID: ")[1].split(")")[0])
                            st.success(f"✅ Selected job for targeted analysis!")
                    else:
                        st.info("📝 No jobs available yet. You can still get general resume feedback!")
                else:
                    st.warning("Could not fetch available jobs. Using general analysis mode.")
            except Exception as e:
                st.warning(f"Error fetching jobs: {str(e)}")
        else:
            job_description = st.text_area(
                "Job Description",
                placeholder="Paste the job description you're applying for to get targeted feedback...",
                height=150
            )
    
    with col2:
        st.markdown("""
        #### 💡 Tips for Better Results
        - Use a well-formatted resume (PDF/DOCX preferred)
        - Select a specific job for targeted analysis
        - Include relevant skills and experience
        - Choose manual entry for jobs not in our database
        - Review feedback and iterate on improvements
        """)
        
        # Show analysis mode
        if selected_job_id:
            st.info("🎯 **Targeted Analysis Mode**: Your resume will be evaluated against the selected job requirements.")
        elif job_description.strip():
            st.info("📝 **Custom Analysis Mode**: Your resume will be analyzed against your provided job description.")
        else:
            st.info("🔍 **General Analysis Mode**: Your resume will receive general feedback and scoring.")
    
    if st.button("🚀 Analyze My Resume", type="primary") and uploaded_file:
        with st.spinner("Analyzing your resume..."):
            try:
                files = {"resume_file": uploaded_file}
                
                # Determine which endpoint to use based on selection
                if selected_job_id:
                    # Use recruiter endpoint for job-specific analysis
                    data = {"bias_free": False}  # Candidates typically want their info included
                    response = requests.post(
                        f"{API_BASE_URL}/recruiter/resumes/{selected_job_id}",
                        files=files,
                        data=data
                    )
                else:
                    # Use candidate endpoint for general analysis or manual job description
                    data = {"job_description_text": job_description or "General analysis"}
                    response = requests.post(
                        f"{API_BASE_URL}/candidate/validate-resume",
                        files=files,
                        data=data
                    )
                
                if response.status_code == 200:
                    result = response.json()
                    display_candidate_results(result)
                else:
                    st.error(f"Analysis failed: {response.text}")
            except Exception as e:
                st.error(f"Error: {str(e)}")

def show_analytics():
    """Show analytics and insights."""
    st.header("📊 Analytics Dashboard")
    
    # Placeholder for analytics
    st.info("📈 Analytics features will be available once you have processed some resumes!")
    
    # Sample visualization
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Score Distribution")
        # Sample data for demonstration
        sample_scores = [65, 78, 82, 91, 45, 67, 89, 73, 56, 84]
        fig = px.histogram(
            x=sample_scores,
            title="Resume Score Distribution",
            labels={'x': 'Score', 'y': 'Count'},
            color_discrete_sequence=['#667eea']
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🎯 Skills Analysis")
        # Sample skills data
        skills_data = {
            'Skill': ['Python', 'SQL', 'Machine Learning', 'Data Analysis', 'Communication'],
            'Frequency': [12, 10, 8, 15, 9]
        }
        fig = px.bar(
            x=skills_data['Skill'],
            y=skills_data['Frequency'],
            title="Most Common Skills",
            labels={'x': 'Skills', 'y': 'Frequency'},
            color_discrete_sequence=['#764ba2']
        )
        st.plotly_chart(fig, use_container_width=True)

def show_system_info():
    """Show system information."""
    st.header("⚙️ System Information")
    
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        if response.status_code == 200:
            health_data = response.json()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🖥️ System Status")
                st.json(health_data)
            
            with col2:
                st.subheader("🔧 Configuration")
                st.markdown("""
                **Backend Features:**
                - ⚡ Groq AI Integration (Ultra-fast)
                - 📄 PyMuPDF Document Processing
                - 🧠 LangGraph Workflow Engine
                - 🗄️ SQLite Database
                - 🔍 ChromaDB Vector Search
                - 🔒 PII Redaction Support
                
                **Frontend Features:**
                - 🎨 Modern Streamlit Interface
                - 📊 Interactive Analytics
                - 📱 Responsive Design
                - 🔄 Real-time API Integration
                """)
        
        st.subheader("🚀 Performance Metrics")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("API Response Time", "~500ms", delta="Fast")
        
        with col2:
            st.metric("Document Processing", "~100ms", delta="Lightning")
        
        with col3:
            st.metric("AI Analysis", "~2-3s", delta="Optimized")
            
    except Exception as e:
        st.error(f"Error fetching system info: {str(e)}")

def process_bulk_resumes(job_id, uploaded_files, bias_free):
    """Process multiple resumes in bulk."""
    with st.spinner(f"🔄 Processing {len(uploaded_files)} resumes... This may take a few minutes."):
        try:
            # Prepare files for upload
            files = []
            for uploaded_file in uploaded_files:
                uploaded_file.seek(0)  # Reset file pointer
                file_content = uploaded_file.read()
                files.append(('resume_files', (uploaded_file.name, file_content, uploaded_file.type or "application/octet-stream")))
            
            data = {"bias_free": bias_free}
            
            # Make bulk API request
            response = requests.post(
                f"{API_BASE_URL}/recruiter/resumes/{job_id}/bulk",
                files=files,
                data=data,
                timeout=300  # 5 minute timeout for bulk processing
            )
            
            if response.status_code == 200:
                results = response.json()
                display_bulk_results(results, uploaded_files, job_id)
            else:
                st.error(f"❌ Bulk processing failed (Status: {response.status_code})")
                st.error(f"Error details: {response.text}")
                
        except Exception as e:
            st.error(f"❌ Error during bulk processing: {str(e)}")
            import traceback
            st.error(f"Traceback: {traceback.format_exc()}")

def display_bulk_results(results, original_files, job_id):
    """Display bulk processing results."""
    st.success(f"🎉 Successfully processed {len(results)} resumes!")
    
    # Summary metrics
    st.markdown("### 📊 Processing Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    scores = [r['final_score'] for r in results if r['final_score'] > 0]
    high_performers = len([s for s in scores if s >= 80])
    medium_performers = len([s for s in scores if 60 <= s < 80])
    
    with col1:
        st.metric("Total Processed", len(results))
    with col2:
        st.metric("High Performers (≥80)", high_performers, delta=f"{(high_performers/len(scores)*100):.1f}%" if scores else "0%")
    with col3:
        st.metric("Medium Match (60-79)", medium_performers, delta=f"{(medium_performers/len(scores)*100):.1f}%" if scores else "0%")
    with col4:
        st.metric("Average Score", f"{sum(scores)/len(scores):.1f}" if scores else "0", delta="Points")
    
    # Top performers section
    st.markdown("---")
    st.markdown("### 🏆 Top Candidates (Ranked by Score)")
    
    if results:
        # Sort results by score (highest first)
        results = sorted(results, key=lambda x: x['final_score'], reverse=True)
        
        # Filter out error results and sort by score
        valid_results = [r for r in results if r['final_score'] > 0]
        
        if valid_results:
            # Display top 10 candidates in a table
            top_candidates = valid_results[:10]
            
            # Create rankings table
            table_data = []
            for i, result in enumerate(top_candidates, 1):
                candidate_name = result.get('candidate_name_redacted') or "Anonymous"
                
                # Determine performance level
                if result['final_score'] >= 80:
                    performance = "🏆 Excellent"
                elif result['final_score'] >= 60:
                    performance = "✅ Good"
                else:
                    performance = "⚠️ Fair"
                
                table_data.append({
                    "Rank": f"#{i}",
                    "Candidate": candidate_name,
                    "Score": f"{result['final_score']}/100",
                    "Verdict": result['verdict'],
                    "Performance": performance,
                    "Skills": f"{result['score_breakdown'].get('skill_score', 0)}/100",
                    "Experience": f"{result['score_breakdown'].get('experience_score', 0)}/100"
                })
            
            # Display as DataFrame
            import pandas as pd
            df = pd.DataFrame(table_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Detailed results for top 3
            st.markdown("---")
            st.markdown("### 🔍 Detailed Analysis - Top 3 Candidates")
            
            for i, result in enumerate(top_candidates[:3], 1):
                with st.expander(f"#{i} - {result.get('candidate_name_redacted') or 'Anonymous'} (Score: {result['final_score']}/100)", expanded=(i==1)):
                    display_evaluation_results(result, unique_id=f"bulk_{i}")
            
            # Show processing errors if any
            error_results = [r for r in results if r['final_score'] == 0 and "Error processing" in r['feedback']]
            if error_results:
                st.markdown("---")
                st.markdown("### ⚠️ Processing Issues")
                for result in error_results:
                    st.warning(f"❌ {result['feedback']}")
        else:
            st.warning("⚠️ No valid results found. All files may have had processing errors.")
    
    # Download results option
    if results:
        st.markdown("---")
        st.markdown("### 📥 Export Results")
        
        # Prepare CSV data
        csv_data = []
        for i, result in enumerate(results, 1):
            csv_data.append({
                "Rank": i,
                "Candidate": result.get('candidate_name_redacted') or "Anonymous",
                "Final_Score": result['final_score'],
                "Verdict": result['verdict'],
                "Skill_Score": result['score_breakdown'].get('skill_score', 0),
                "Experience_Score": result['score_breakdown'].get('experience_score', 0),
                "Education_Score": result['score_breakdown'].get('education_score', 0),
                "Matched_Skills": "; ".join(result['score_breakdown'].get('matched_skills', [])),
                "Missing_Skills": "; ".join(result['missing_skills']),
                "Feedback": result['feedback']
            })
        
        import pandas as pd
        csv_df = pd.DataFrame(csv_data)
        csv_string = csv_df.to_csv(index=False)
        
        st.download_button(
            label="📊 Download Results as CSV",
            data=csv_string,
            file_name=f"bulk_resume_analysis_{job_id}_{len(results)}_candidates.csv",
            mime="text/csv"
        )

def display_evaluation_results(result, unique_id=None):
    """Display resume evaluation results."""
    # Generate unique key for plotly chart
    chart_key = f"eval_chart_{unique_id}" if unique_id else "eval_chart_single"
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Score visualization
        score = result.get('final_score', 0) if isinstance(result, dict) else result.final_score
        verdict = result.get('verdict', 'Unknown') if isinstance(result, dict) else result.verdict
        
        # Create gauge chart
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = score,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Overall Score"},
            delta = {'reference': 70},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "gray"},
                    {'range': [80, 100], 'color': "lightgreen"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True, key=chart_key)
    
    with col2:
        # Handle both dict and object access
        if isinstance(result, dict):
            candidate_name = result.get('candidate_name_redacted', 'Anonymous')
        else:
            candidate_name = getattr(result, 'candidate_name_redacted', 'Anonymous') or 'Anonymous'
            
        st.markdown(f"""
        <div class="metric-card" style="background: #2d2d2d; border: 2px solid #667eea; border-radius: 12px; padding: 1.5rem; box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);">
            <h3 style="color: #ffffff !important; margin-bottom: 1rem; font-weight: 700 !important; font-size: 20px !important;">📊 Evaluation Summary</h3>
            <p style="color: #ffffff !important; margin: 0.5rem 0; font-size: 16px !important; font-weight: 500 !important;"><strong style="color: #ffffff !important;">Final Score:</strong> <span style="color: #22c55e !important; font-weight: 700 !important; font-size: 18px !important;">{score}/100</span></p>
            <p style="color: #ffffff !important; margin: 0.5rem 0; font-size: 16px !important; font-weight: 500 !important;"><strong style="color: #ffffff !important;">Verdict:</strong> <span style="color: #667eea !important; font-weight: 600 !important;">{verdict}</span></p>
            <p style="color: #ffffff !important; margin: 0.5rem 0; font-size: 16px !important; font-weight: 500 !important;"><strong style="color: #ffffff !important;">Candidate:</strong> <span style="color: #ffffff !important; font-weight: 500 !important;">{candidate_name}</span></p>
        </div>
        """, unsafe_allow_html=True)
    
    # Score breakdown
    st.subheader("📈 Detailed Breakdown")
    if isinstance(result, dict):
        breakdown = result.get('score_breakdown', {})
        feedback = result.get('feedback', 'No feedback available')
    else:
        breakdown = getattr(result, 'score_breakdown', {})
        feedback = getattr(result, 'feedback', 'No feedback available')
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Skills Match", f"{breakdown.get('skill_score', 0)}/100")
    with col2:
        st.metric("Experience", f"{breakdown.get('experience_score', 0)}/100")
    with col3:
        st.metric("Education", f"{breakdown.get('education_score', 0)}/100")
    
    # Feedback
    st.subheader("💬 AI Feedback")
    
    # Display feedback with proper text wrapping and full content
    feedback_container = st.container()
    with feedback_container:
        st.markdown(f"""
        <div class="success-box" style="max-height: none; overflow: visible;">
            <p style="margin: 0; line-height: 1.6; color: #ffffff !important; white-space: pre-wrap; word-wrap: break-word; font-weight: 500 !important; font-size: 16px !important;">
                {feedback}
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Display as regular text for better readability in a scrollable container
        st.markdown("**📝 Complete AI Feedback:**")
        st.text_area("", value=feedback, height=150, disabled=True, key=f"feedback_{unique_id}")

def display_candidate_results(result):
    """Display candidate portal results."""
    score = result['final_score']
    verdict = result['verdict']
    
    # Score card
    if score >= 80:
        card_class = "success-box"
        emoji = "🎉"
    elif score >= 60:
        card_class = "warning-box"
        emoji = "👍"
    else:
        card_class = "error-box"
        emoji = "💪"
    
    st.markdown(f"""
    <div class="{card_class}">
        <h3>{emoji} Your Resume Score: {score}/100 ({verdict})</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Detailed breakdown
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Score Breakdown")
        breakdown = result.get('score_breakdown', {})
        
        # Create bar chart
        categories = ['Skills', 'Experience', 'Education']
        scores = [
            breakdown.get('skill_score', 0),
            breakdown.get('experience_score', 0),
            breakdown.get('education_score', 0)
        ]
        
        fig = px.bar(
            x=categories,
            y=scores,
            title="Score by Category",
            color=scores,
            color_continuous_scale="viridis"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("💡 Personalized Feedback")
        st.markdown(f"""
        <div style="background: #f8f9fa; padding: 1rem; border-radius: 8px; height: 350px; overflow-y: auto;">
            {result.get('feedback', 'No feedback available')}
        </div>
        """, unsafe_allow_html=True)

def display_job_results(results):
    """Display job results summary."""
    st.subheader(f"📋 Results for: {results['job_title']} at {results['company']}")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Applications", results['total_applications'])
    with col2:
        st.metric("Job ID", results['job_id'])
    with col3:
        st.metric("Company", results['company'])
    
    if results['evaluations']:
        # Convert to DataFrame for easy display
        df = pd.DataFrame(results['evaluations'])
        st.subheader("📊 Candidate Rankings")
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No evaluations found for this job yet.")

if __name__ == "__main__":
    main()