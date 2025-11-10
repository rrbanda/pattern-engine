#!/bin/bash
# Quick setup script for pattern engine

set -e

echo "🚀 Setting up Pattern Engine..."
echo ""

# Check Python version
echo "📋 Checking Python version..."
python --version

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "🔨 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo " Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -e .

# Setup environment file
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your OPENAI_API_KEY"
else
    echo " .env file already exists"
fi

# Create data directories
echo "📁 Creating data directories..."
mkdir -p data/patterns
mkdir -p outputs/decisions
mkdir -p outputs/metrics

# Generate test data
echo "📊 Generating test data..."
python scripts/generate_test_data.py

echo ""
echo " Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env with your API key"
echo "  2. Run: python main.py learn"
echo "  3. Run: python main.py process"
echo "  Or start LangGraph Dev: langgraph dev"
echo ""

