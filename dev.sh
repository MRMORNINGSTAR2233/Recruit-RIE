#!/bin/bash

# Development and Testing Script for Ultimate Resume Intelligence Engine
# This script provides convenient commands for development workflow

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}=== $1 ===${NC}"
}

# Check if virtual environment is activated
check_venv() {
    if [[ "$VIRTUAL_ENV" == "" ]]; then
        print_warning "Virtual environment not activated. Run: source venv/bin/activate"
        return 1
    fi
    return 0
}

# Install dependencies
install() {
    print_header "Installing Dependencies"
    
    if [ ! -d "venv" ]; then
        print_status "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    print_status "Activating virtual environment..."
    source venv/bin/activate
    
    print_status "Installing requirements..."
    pip install -r requirements.txt
    
    print_status "Downloading spaCy model..."
    python -m spacy download en_core_web_sm
    
    print_status "Installation complete!"
}

# Run tests
test() {
    print_header "Running Tests"
    
    if ! check_venv; then
        print_error "Please activate virtual environment first"
        exit 1
    fi
    
    if [ ! -f ".env" ]; then
        print_warning "No .env file found. Creating from .env.example..."
        cp .env.example .env
        print_warning "Please set your Google API key in .env file"
    fi
    
    print_status "Running pytest..."
    pytest test_main.py -v --tb=short
    
    print_status "Tests completed!"
}

# Start development server
dev() {
    print_header "Starting Development Server"
    
    if ! check_venv; then
        print_error "Please activate virtual environment first"
        exit 1
    fi
    
    if [ ! -f ".env" ]; then
        print_error "No .env file found. Please create one from .env.example"
        exit 1
    fi
    
    # Check if Google API key is set
    if grep -q "your_google_api_key_here" .env; then
        print_error "Please set your Google API key in .env file"
        exit 1
    fi
    
    print_status "Starting FastAPI development server..."
    print_status "API Documentation: http://localhost:8000/docs"
    print_status "Health Check: http://localhost:8000/health"
    
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
}

# Production start
start() {
    print_header "Starting Production Server"
    
    if ! check_venv; then
        print_error "Please activate virtual environment first"
        exit 1
    fi
    
    print_status "Starting production server..."
    python app/main.py
}

# Clean up generated files
clean() {
    print_header "Cleaning Up"
    
    print_status "Removing database..."
    rm -f resume_intelligence.db
    
    print_status "Removing ChromaDB..."
    rm -rf chroma_db
    
    print_status "Removing Python cache..."
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -name "*.pyc" -delete 2>/dev/null || true
    
    print_status "Cleanup complete!"
}

# Docker operations
docker_build() {
    print_header "Building Docker Image"
    docker build -t resume-intelligence .
    print_status "Docker image built successfully!"
}

docker_run() {
    print_header "Running Docker Container"
    
    if [ ! -f ".env" ]; then
        print_error "No .env file found. Please create one from .env.example"
        exit 1
    fi
    
    # Load environment variables
    source .env
    
    docker run -d \
        --name resume-intelligence \
        -p 8000:8000 \
        -e GOOGLE_API_KEY="$GOOGLE_API_KEY" \
        -v $(pwd)/data:/app/data \
        resume-intelligence
    
    print_status "Container started! Access at http://localhost:8000"
}

docker_compose_up() {
    print_header "Starting with Docker Compose"
    
    if [ ! -f ".env" ]; then
        print_error "No .env file found. Please create one from .env.example"
        exit 1
    fi
    
    mkdir -p data uploads logs
    docker-compose up -d
    
    print_status "Services started! Access at http://localhost:8000"
}

docker_compose_down() {
    print_header "Stopping Docker Compose Services"
    docker-compose down
    print_status "Services stopped!"
}

# API testing functions
test_api() {
    print_header "Testing API Endpoints"
    
    BASE_URL="http://localhost:8000"
    
    print_status "Testing health check..."
    curl -s "$BASE_URL/health" | jq '.' || print_error "Health check failed"
    
    print_status "Testing job creation..."
    JOB_RESPONSE=$(curl -s -X POST "$BASE_URL/job-descriptions" \
        -H "Content-Type: application/json" \
        -d '{
            "job_title": "Test Developer",
            "company": "Test Company", 
            "job_description": "Looking for a Python developer with FastAPI experience."
        }')
    
    echo "$JOB_RESPONSE" | jq '.'
    
    JOB_ID=$(echo "$JOB_RESPONSE" | jq -r '.job_id')
    
    if [ "$JOB_ID" != "null" ]; then
        print_status "Job created with ID: $JOB_ID"
        
        print_status "Testing job listing..."
        curl -s "$BASE_URL/jobs" | jq '.'
        
        print_status "Testing job results..."
        curl -s "$BASE_URL/jobs/$JOB_ID/results" | jq '.'
    fi
}

# Create sample test resume
create_test_resume() {
    print_header "Creating Test Resume"
    
    cat > test_resume.txt << 'EOF'
John Smith
Senior Python Developer

Experience:
- 5 years of Python development experience
- Expert in FastAPI, Django, and Flask frameworks
- Strong background in REST API development
- Experience with PostgreSQL, MongoDB, and Redis
- Proficient in Docker, Kubernetes, and AWS
- Test-driven development with pytest and unittest
- Version control with Git and GitHub

Education:
- Master's Degree in Computer Science
- Stanford University, 2018

Skills:
- Programming: Python, JavaScript, SQL
- Frameworks: FastAPI, Django, Flask, React
- Databases: PostgreSQL, MongoDB, Redis
- Cloud: AWS, Docker, Kubernetes
- Tools: Git, Jenkins, Terraform

Projects:
- Built microservices architecture serving 1M+ users
- Designed and implemented RESTful APIs
- Led team of 5 developers on critical projects
EOF
    
    print_status "Test resume created: test_resume.txt"
}

# Show usage
usage() {
    echo "Ultimate Resume Intelligence Engine - Development Script"
    echo ""
    echo "Usage: $0 {command}"
    echo ""
    echo "Commands:"
    echo "  install           Install dependencies and setup environment"
    echo "  test              Run all tests"
    echo "  dev               Start development server with auto-reload"
    echo "  start             Start production server"
    echo "  clean             Clean up generated files and cache"
    echo ""
    echo "Docker Commands:"
    echo "  docker-build      Build Docker image"
    echo "  docker-run        Run Docker container"
    echo "  docker-up         Start with docker-compose"
    echo "  docker-down       Stop docker-compose services"
    echo ""
    echo "Testing Commands:"
    echo "  test-api          Test API endpoints (server must be running)"
    echo "  create-resume     Create sample test resume file"
    echo ""
    echo "Examples:"
    echo "  $0 install        # Setup environment"
    echo "  $0 dev            # Start development"
    echo "  $0 test           # Run tests"
    echo "  $0 docker-up      # Start with Docker"
}

# Main script logic
case "$1" in
    install)
        install
        ;;
    test)
        test
        ;;
    dev)
        dev
        ;;
    start)
        start
        ;;
    clean)
        clean
        ;;
    docker-build)
        docker_build
        ;;
    docker-run)
        docker_run
        ;;
    docker-up)
        docker_compose_up
        ;;
    docker-down)
        docker_compose_down
        ;;
    test-api)
        test_api
        ;;
    create-resume)
        create_test_resume
        ;;
    *)
        usage
        exit 1
        ;;
esac