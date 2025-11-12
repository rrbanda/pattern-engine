#!/bin/bash
# Start LangGraph Dev Server with Neo4j Configuration

set -e

echo "🚀 Starting Pattern Engine LangGraph Server..."
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Check if package is installed
if ! python -c "import src.graph.workflow" 2>/dev/null; then
    echo "📦 Installing pattern-engine package..."
    pip install -e . --quiet
    echo "✓ Package installed"
fi

# Set Neo4j environment variables
export NEO4J_URI="${NEO4J_URI:-bolt://localhost:7687}"
export NEO4J_USERNAME="${NEO4J_USERNAME:-neo4j}"
export NEO4J_PASSWORD="${NEO4J_PASSWORD:-payments123}"
export NEO4J_DATABASE="${NEO4J_DATABASE:-payments}"

# Set LLM environment variables
export OPENAI_API_BASE="${OPENAI_API_BASE:-https://lss-lss.apps.prod.rhoai.rh-aiservices-bu.com/v1/openai/v1}"
export OPENAI_API_KEY="${OPENAI_API_KEY:-not-needed}"
export MODEL_NAME="${MODEL_NAME:-llama-4-scout-17b-16e-w4a16}"

# Disable LangSmith completely - use local tracing only
unset LANGSMITH_API_KEY
unset LANGSMITH_TRACING
unset LANGCHAIN_TRACING_V2
export LANGCHAIN_TRACING_V2=false

echo "✓ Environment configured (LangSmith disabled, local tracing only)"
echo ""
echo "🔌 Neo4j: $NEO4J_URI"
echo "🤖 LLM: $MODEL_NAME"
echo ""
echo "🌐 Starting server on port 2024..."
echo ""

# Start LangGraph dev server
langgraph dev --no-browser --port 2024

# Note: Server will print these URLs when ready:
# - Studio UI: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
# - API: http://127.0.0.1:2024
# - Docs: http://127.0.0.1:2024/docs

