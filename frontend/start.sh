#!/bin/bash

# Resume Intelligence Engine - Frontend Launcher
echo "🚀 Starting Resume Intelligence Engine Frontend..."
echo "📱 Make sure the backend is running on http://127.0.0.1:8000"
echo ""

# Check if virtual environment is activated
if [[ "$VIRTUAL_ENV" != "" ]]; then
    echo "✅ Virtual environment detected: $VIRTUAL_ENV"
else
    echo "⚠️  No virtual environment detected. Consider activating one:"
    echo "   source .venv/bin/activate"
fi

echo ""
echo "🌐 Starting Streamlit app..."
echo "📧 Access the app at: http://localhost:8501"
echo ""

# Start the Streamlit app
streamlit run app.py --server.port=8501 --server.address=0.0.0.0