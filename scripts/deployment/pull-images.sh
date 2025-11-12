#!/bin/bash
# Pull Pattern Engine images from Quay.io registry

set -e

# Configuration
REGISTRY="${REGISTRY:-quay.io/rbrhssa/payments}"
BACKEND_IMAGE="${REGISTRY}-backend:latest"
UI_IMAGE="${REGISTRY}-ui:latest"

echo "📥 Pulling Pattern Engine Images from Quay.io..."
echo ""
echo "Registry: $REGISTRY"
echo ""

# Pull backend image
echo "📦 Pulling backend image..."
podman pull $BACKEND_IMAGE

echo ""
echo "✓ Backend image pulled"
echo ""

# Pull UI image
echo "📦 Pulling UI image..."
podman pull $UI_IMAGE

echo ""
echo "✓ UI image pulled"
echo ""

echo "✅ All Images Pulled Successfully!"
echo ""
echo "📋 Available Images:"
podman images | grep -E "rbrhssa/payments|REPOSITORY"
echo ""
echo "🚀 Next Steps:"
echo "  Deploy pod:  ./pod-deploy.sh"
echo ""

