# Scripts Directory

Organized scripts for managing the Pattern Engine system.

## 📁 Directory Structure

### `/deployment`
Container and OpenShift deployment scripts:
- `build-images.sh` - Build backend and UI container images
- `push-images.sh` - Push images to Quay.io registry
- `pull-images.sh` - Pull images from Quay.io registry
- `pod-deploy.sh` - Deploy Podman pod locally
- `pod-deploy-openshift.sh` - Deploy to OpenShift cluster
- `pod-logs.sh` - View pod logs

### `/server`
Server management scripts:
- `start-server.sh` - Start LangGraph development server
- `RUN_STREAMLIT.sh` - Start Streamlit UI

### `/data`
Data management scripts:
- `load_data_to_neo4j.py` - Load demo data into Neo4j
- `generate_test_data.py` - Generate synthetic test data

## 🚀 Quick Start

### Local Development
```bash
# Start backend
./scripts/server/start-server.sh

# Start UI (in another terminal)
./scripts/server/RUN_STREAMLIT.sh

# Load data
python scripts/data/load_data_to_neo4j.py
```

### Container Deployment
```bash
# Build images
./scripts/deployment/build-images.sh

# Push to registry
./scripts/deployment/push-images.sh

# Deploy locally
./scripts/deployment/pod-deploy.sh

# Deploy to OpenShift
./scripts/deployment/pod-deploy-openshift.sh
```

## 📚 Documentation

See `/docs` directory for detailed documentation.
