#!/bin/bash
# Push Pattern Engine images to Quay.io registry

set -e

# Configuration
REGISTRY="${REGISTRY:-quay.io/rbrhssa/payments}"
BACKEND_IMAGE="${REGISTRY}-backend:latest"
UI_IMAGE="${REGISTRY}-ui:latest"

echo "📤 Pushing Pattern Engine Images to Quay.io..."
echo ""
echo "Registry: $REGISTRY"
echo "Backend:  $BACKEND_IMAGE"
echo "UI:       $UI_IMAGE"
echo ""

# Check if images exist locally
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

# Check if logged in to Quay.io
echo "🔐 Checking Quay.io authentication..."
if ! podman login quay.io --get-login > /dev/null 2>&1; then
    echo "❌ Not logged in to Quay.io"
    echo ""
    echo "Please login first:"
    echo "  podman login quay.io"
    echo ""
    echo "Use your Quay.io credentials or robot account token."
    exit 1
fi

echo "✓ Authenticated to Quay.io"
echo ""

# Push backend image
echo "📦 Pushing backend image..."
podman push $BACKEND_IMAGE

echo ""
echo "✓ Backend image pushed"
echo ""

# Push UI image
echo "📦 Pushing UI image..."
podman push $UI_IMAGE

echo ""
echo "✓ UI image pushed"
echo ""

echo "✅ All Images Pushed Successfully!"
echo ""
echo "🌐 Images available at:"
echo "  Backend: $BACKEND_IMAGE"
echo "  UI:      $UI_IMAGE"
echo ""
echo "🚢 OpenShift Deployment:"
echo "  Update image references in your deployment YAML:"
echo "    image: $BACKEND_IMAGE"
echo "    image: $UI_IMAGE"
echo ""
echo "🔄 Pull images on another machine:"
echo "  podman pull $BACKEND_IMAGE"
echo "  podman pull $UI_IMAGE"
echo ""

