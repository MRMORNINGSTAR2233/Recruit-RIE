@echo off
echo 🚀 Starting Resume Intelligence Engine Frontend...
echo 📱 Make sure the backend is running on http://127.0.0.1:8000
echo.

echo 🌐 Starting Streamlit app...
echo 📧 Access the app at: http://localhost:8501
echo.

streamlit run app.py --server.port=8501 --server.address=0.0.0.0