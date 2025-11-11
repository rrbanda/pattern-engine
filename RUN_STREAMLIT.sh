#!/bin/bash
# Quick start script for Streamlit UI

set -e

echo "🚀 Starting Pattern Engine Streamlit UI"
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Install Streamlit dependencies if needed
echo "📦 Installing Streamlit dependencies..."
pip install -q streamlit requests pyyaml pydantic

echo ""
echo " Dependencies installed"
echo ""
echo "🌐 Starting Streamlit on http://localhost:8501"
echo ""
echo "📝 Make sure agentic platform API server is running:"
echo "   Terminal 1: Start your agentic platform API server"
echo "   Terminal 2: (this Streamlit UI)"
echo ""

# Run Streamlit
streamlit run streamlit_app.py --server.port 8501

