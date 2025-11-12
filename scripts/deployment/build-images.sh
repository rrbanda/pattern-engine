#!/bin/bash
# Build Pattern Engine container images with Podman

set -e

echo "🔨 Building Pattern Engine Container Images..."
echo ""

# Configuration
REGISTRY="${REGISTRY:-quay.io/rbrhssa/payments}"
BACKEND_IMAGE="${REGISTRY}-backend:latest"
UI_IMAGE="${REGISTRY}-ui:latest"
BUILD_ARGS="--format docker"

# Build backend image
echo "📦 Building backend image..."
echo "  Image: $BACKEND_IMAGE"
echo "  Containerfile: Containerfile.backend"
echo ""

podman build $BUILD_ARGS \
    -f Containerfile.backend \
    -t $BACKEND_IMAGE \
    .

echo ""
echo "✓ Backend image built successfully"
echo ""

# Build UI image
echo "📦 Building UI image..."
echo "  Image: $UI_IMAGE"
echo "  Containerfile: Containerfile.ui"
echo ""

podman build $BUILD_ARGS \
    -f Containerfile.ui \
    -t $UI_IMAGE \
    .

echo ""
echo "✓ UI image built successfully"
echo ""

# List built images
echo "📋 Built Images:"
podman images | grep -E "rbrhssa/payments|REPOSITORY"
echo ""

# Show image sizes
echo "📊 Image Sizes:"
echo "  Backend: $(podman image inspect $BACKEND_IMAGE --format '{{.Size}}' | numfmt --to=iec-i --suffix=B)"
echo "  UI:      $(podman image inspect $UI_IMAGE --format '{{.Size}}' | numfmt --to=iec-i --suffix=B)"
echo ""

echo "✅ Build Complete!"
echo ""
echo "🚀 Next Steps:"
echo "  1. Deploy locally:      ./pod-deploy.sh"
echo "  2. Push to registry:    ./push-images.sh"
echo "  3. Or test individually:"
echo "     podman run -p 2024:2024 $BACKEND_IMAGE"
echo "     podman run -p 8501:8501 $UI_IMAGE"
echo ""

