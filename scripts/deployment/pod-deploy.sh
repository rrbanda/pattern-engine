#!/bin/bash
# Deploy Pattern Engine with Backend + UI in a single Podman pod

set -e

# Configuration
POD_NAME="pattern-engine-pod"
BACKEND_CONTAINER="pattern-engine-backend"
UI_CONTAINER="pattern-engine-ui"
REGISTRY="${REGISTRY:-quay.io/rbrhssa/payments}"
BACKEND_IMAGE="${REGISTRY}-backend:latest"
UI_IMAGE="${REGISTRY}-ui:latest"

# Neo4j Configuration (adjust these for your environment)
NEO4J_URI="${NEO4J_URI:-bolt://host.containers.internal:7687}"
NEO4J_USERNAME="${NEO4J_USERNAME:-neo4j}"
NEO4J_PASSWORD="${NEO4J_PASSWORD:-payments123}"
NEO4J_DATABASE="${NEO4J_DATABASE:-payments}"

# LLM Configuration
OPENAI_API_BASE="${OPENAI_API_BASE:-https://lss-lss.apps.prod.rhoai.rh-aiservices-bu.com/v1/openai/v1}"
OPENAI_API_KEY="${OPENAI_API_KEY:-not-needed}"
MODEL_NAME="${MODEL_NAME:-llama-4-scout-17b-16e-w4a16}"

echo "🚀 Deploying Pattern Engine Pod..."
echo ""
echo "Configuration:"
echo "  Pod: $POD_NAME"
echo "  Backend Port: 2024"
echo "  UI Port: 8501"
echo "  Neo4j: $NEO4J_URI"
echo "  Model: $MODEL_NAME"
echo ""

# Check if images exist
echo "📦 Checking images..."
if ! podman image exists $BACKEND_IMAGE; then
    echo "❌ Backend image not found: $BACKEND_IMAGE"
    echo "   Run: ./build-images.sh"
    exit 1
fi

if ! podman image exists $UI_IMAGE; then
    echo "❌ UI image not found: $UI_IMAGE"
    echo "   Run: ./build-images.sh"
    exit 1
fi

echo "✓ Images found"
echo ""

# Stop and remove existing pod if it exists
if podman pod exists $POD_NAME; then
    echo "🧹 Removing existing pod..."
    podman pod stop $POD_NAME 2>/dev/null || true
    podman pod rm $POD_NAME 2>/dev/null || true
fi

# Create pod with published ports
echo "📦 Creating pod..."
podman pod create \
    --name $POD_NAME \
    --publish 2024:2024 \
    --publish 8501:8501

echo "✓ Pod created"
echo ""

# Start backend container
echo "🔧 Starting backend container..."
podman run -d \
    --pod $POD_NAME \
    --name $BACKEND_CONTAINER \
    -e NEO4J_URI="$NEO4J_URI" \
    -e NEO4J_USERNAME="$NEO4J_USERNAME" \
    -e NEO4J_PASSWORD="$NEO4J_PASSWORD" \
    -e NEO4J_DATABASE="$NEO4J_DATABASE" \
    -e OPENAI_API_BASE="$OPENAI_API_BASE" \
    -e OPENAI_API_KEY="$OPENAI_API_KEY" \
    -e MODEL_NAME="$MODEL_NAME" \
    -e LANGCHAIN_TRACING_V2="false" \
    $BACKEND_IMAGE

echo "✓ Backend container started"
echo ""

# Start UI container (connects to backend via localhost within pod)
echo "🎨 Starting UI container..."
podman run -d \
    --pod $POD_NAME \
    --name $UI_CONTAINER \
    -e PATTERN_ENGINE_API_URL="http://localhost:2024" \
    -e NEO4J_URI="$NEO4J_URI" \
    -e NEO4J_USERNAME="$NEO4J_USERNAME" \
    -e NEO4J_PASSWORD="$NEO4J_PASSWORD" \
    $UI_IMAGE

echo "✓ UI container started"
echo ""

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 5

# Check backend health
echo "🔍 Checking backend health..."
for i in {1..30}; do
    if curl -s http://localhost:2024/ok > /dev/null 2>&1; then
        echo "✓ Backend is healthy"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "❌ Backend health check timeout"
        echo ""
        echo "Backend logs:"
        podman logs $BACKEND_CONTAINER --tail 20
        exit 1
    fi
    sleep 2
done

# Check UI health
echo "🔍 Checking UI health..."
for i in {1..30}; do
    if curl -s http://localhost:8501/_stcore/health > /dev/null 2>&1; then
        echo "✓ UI is healthy"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "❌ UI health check timeout"
        echo ""
        echo "UI logs:"
        podman logs $UI_CONTAINER --tail 20
        exit 1
    fi
    sleep 2
done

echo ""
echo "✅ Pattern Engine Pod Deployed Successfully!"
echo ""
echo "🌐 Access Points:"
echo "  Backend API: http://localhost:2024"
echo "  Streamlit UI: http://localhost:8501"
echo ""
echo "📊 Management Commands:"
echo "  View pod status:     podman pod ps"
echo "  View containers:     podman ps --pod"
echo "  Backend logs:        podman logs -f $BACKEND_CONTAINER"
echo "  UI logs:             podman logs -f $UI_CONTAINER"
echo "  Stop pod:            podman pod stop $POD_NAME"
echo "  Remove pod:          podman pod rm $POD_NAME"
echo ""
echo "🧪 Quick Test:"
echo "  curl http://localhost:2024/ok"
echo "  open http://localhost:8501"
echo ""

