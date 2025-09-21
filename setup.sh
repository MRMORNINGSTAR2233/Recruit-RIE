#!/bin/bash

# Ultimate Resume Intelligence Engine Setup Script
# This script sets up the complete backend environment

echo "🚀 Setting up Ultimate Resume Intelligence Engine..."

# Check if Python 3.8+ is installed
python_version=$(python3 --version 2>&1 | grep -o '[0-9]\+\.[0-9]\+' | head -1)
major_version=$(echo $python_version | cut -d. -f1)
minor_version=$(echo $python_version | cut -d. -f2)

if [[ $major_version -lt 3 ]] || [[ $major_version -eq 3 && $minor_version -lt 8 ]]; then
    echo "❌ Python 3.8+ is required. Current version: $python_version"
    exit 1
fi

echo "✅ Python version: $python_version"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📋 Installing Python packages..."
pip install -r requirements.txt

# Download spaCy model
echo "🧠 Downloading spaCy English model..."
python -m spacy download en_core_web_sm

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "⚠️  Please update the .env file with your Google API key!"
else
    echo "✅ .env file already exists"
fi

# Create necessary directories
echo "📁 Creating necessary directories..."
mkdir -p chroma_db
mkdir -p uploads
mkdir -p logs

# Check if Google API key is set
if [ -f .env ]; then
    if grep -q "GOOGLE_API_KEY=your_google_api_key_here" .env; then
        echo "⚠️  WARNING: Please set your actual Google API key in .env file"
        echo "   You can get one from: https://makersuite.google.com/app/apikey"
    fi
fi

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "To start the application:"
echo "1. Set your Google API key in .env file"
echo "2. Run: source venv/bin/activate"
echo "3. Run: python app/main.py"
echo "   Or: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "API Documentation will be available at: http://localhost:8000/docs"
echo "Health check: http://localhost:8000/health"