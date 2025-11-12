# 🐳 Container Deployment Guide

Production-grade containerized deployment for Pattern Engine with **Backend + UI in a single Podman pod**.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│  Pattern Engine Pod (pattern-engine-pod)        │
│                                                  │
│  ┌──────────────────────┐  ┌─────────────────┐ │
│  │  Backend Container   │  │  UI Container   │ │
│  │  (LangGraph API)     │  │  (Streamlit)    │ │
│  │                      │  │                 │ │
│  │  Port: 2024          │  │  Port: 8501     │ │
│  │  Image: backend:latest│  │ Image: ui:latest│ │
│  └──────────────────────┘  └─────────────────┘ │
│             ↓                       ↓           │
│         localhost                localhost      │
└─────────────────────────────────────────────────┘
           ↓                              ↓
    http://localhost:2024      http://localhost:8501
       (API Endpoint)             (Web Interface)
```

**Key Features:**
- ✅ Two containers share the same network namespace (pod)
- ✅ UI connects to backend via `localhost:2024` (no external routing needed)
- ✅ Both use Red Hat UBI 9 base images (OpenShift compatible)
- ✅ Non-root user (UID 1001, GID 0)
- ✅ Health checks built-in
- ✅ Proper file permissions for OpenShift SCC

---

## 🚀 Quick Start

### Prerequisites
```bash
# Install Podman (if not already installed)
brew install podman  # macOS
# OR
sudo dnf install podman  # RHEL/Fedora

# Start Podman machine (macOS only)
podman machine init
podman machine start

# Verify
podman --version
```

### 1. Build Images
```bash
./build-images.sh
```

**What it does:**
- Builds `quay.io/rbrhssa/payments-backend:latest` (LangGraph API server)
- Builds `quay.io/rbrhssa/payments-ui:latest` (Streamlit interface)
- Tags images for Quay.io registry
- Shows image sizes and details

**Expected output:**
```
✓ Backend image built successfully
✓ UI image built successfully
📊 Image Sizes:
  Backend: 1.2 GiB
  UI:      1.3 GiB
```

### 2. (Optional) Push to Quay.io Registry

```bash
# Login to Quay.io
podman login quay.io
# Enter your username and password or robot account token

# Push images
./push-images.sh
```

**What it does:**
- Verifies authentication to Quay.io
- Pushes backend image to `quay.io/rbrhssa/payments-backend:latest`
- Pushes UI image to `quay.io/rbrhssa/payments-ui:latest`

**Note:** Images are publicly accessible once pushed.

---

### 3. Deploy Pod (Local)

```bash
./pod-deploy.sh
```

**For remote deployments, pull images first:**
```bash
./pull-images.sh  # Downloads from quay.io
./pod-deploy.sh   # Deploys locally
```

**What it does:**
- Creates a pod named `pattern-engine-pod`
- Starts backend container (port 2024)
- Starts UI container (port 8501)
- Performs health checks
- Displays access URLs

**Expected output:**
```
✅ Pattern Engine Pod Deployed Successfully!

🌐 Access Points:
  Backend API: http://localhost:2024
  Streamlit UI: http://localhost:8501
```

---

### 4. Access Services

```bash
# Backend API
curl http://localhost:2024/ok
# Expected: {"ok":true}

# Streamlit UI
open http://localhost:8501
# OR
firefox http://localhost:8501
```

---

## 📊 Management Commands

### View Status
```bash
# Pod status
podman pod ps

# All containers in pod
podman ps --pod

# Detailed pod info
podman pod inspect pattern-engine-pod
```

### View Logs
```bash
# Both containers (recommended)
./pod-logs.sh

# Backend only
./pod-logs.sh backend

# UI only
./pod-logs.sh ui

# OR manually
podman logs -f pattern-engine-backend
podman logs -f pattern-engine-ui
```

### Stop/Start
```bash
# Stop pod (keeps containers)
podman pod stop pattern-engine-pod

# Start pod
podman pod start pattern-engine-pod

# Restart pod
podman pod restart pattern-engine-pod
```

### Remove
```bash
# Stop and remove pod + containers
podman pod stop pattern-engine-pod
podman pod rm pattern-engine-pod

# Remove images (if needed)
podman rmi quay.io/rbrhssa/payments-backend:latest
podman rmi quay.io/rbrhssa/payments-ui:latest
```

---

## 🔧 Configuration

### Environment Variables

Edit `pod-deploy.sh` to customize:

```bash
# Neo4j Connection
NEO4J_URI="bolt://host.containers.internal:7687"
NEO4J_USERNAME="neo4j"
NEO4J_PASSWORD="your-password"
NEO4J_DATABASE="payments"

# LLM Endpoint
OPENAI_API_BASE="https://your-llm-endpoint.com/v1"
OPENAI_API_KEY="your-api-key"
MODEL_NAME="llama-4-scout-17b-16e-w4a16"
```

**Note:** `host.containers.internal` resolves to host machine (for local Neo4j).

---

## 🧪 Testing

### Test Backend
```bash
# Health check
curl http://localhost:2024/ok

# Create thread
THREAD_ID=$(curl -s -X POST 'http://localhost:2024/threads' \
  -H 'Content-Type: application/json' -d '{}' | \
  python3 -c "import sys, json; print(json.load(sys.stdin)['thread_id'])")

echo "Thread: $THREAD_ID"

# Test anomaly detection
curl -X POST "http://localhost:2024/threads/$THREAD_ID/runs/stream" \
  -H 'Content-Type: application/json' \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "mode": "process",
      "anomaly_detection_enabled": true,
      "new_payments": [{
        "payment_id": "TEST_001",
        "amount": 500000.0,
        "currency": "USD",
        "counterparty_name": "Company-30",
        "is_high_value": true,
        "timestamp": "2025-11-11T14:00:00Z",
        "business_day": "Monday",
        "hour_of_day": 14
      }]
    }
  }' --no-buffer | head -20
```

### Test UI
```bash
# UI health check
curl http://localhost:8501/_stcore/health

# Open in browser
open http://localhost:8501
```

---

## 🐛 Troubleshooting

### Pod won't start
```bash
# Check pod logs
podman pod logs pattern-engine-pod

# Check individual container logs
podman logs pattern-engine-backend
podman logs pattern-engine-ui

# Verify images exist
podman images | grep pattern-engine
```

### Backend health check fails
```bash
# Check if Neo4j is reachable
podman exec -it pattern-engine-backend \
  python -c "from neo4j import GraphDatabase; print('Neo4j OK')"

# Check environment variables
podman exec -it pattern-engine-backend env | grep NEO4J
```

### UI can't connect to backend
```bash
# Verify backend is running
curl http://localhost:2024/ok

# Check UI environment
podman exec -it pattern-engine-ui env | grep API_URL

# Both containers should be in same pod
podman ps --pod | grep pattern-engine
```

### Port already in use
```bash
# Find process using port 2024
lsof -i :2024

# Or port 8501
lsof -i :8501

# Stop existing pod
podman pod stop pattern-engine-pod
```

---

## 🚢 OpenShift Deployment

### Deploy to OpenShift

**Option A: Using Quay.io Images (Recommended)**
```bash
# Login to OpenShift
oc login --server=https://your-cluster.com

# Create project
oc new-project pattern-engine

# Images are already on Quay.io - just reference them in deployment
# See openshift-deployment.yaml below
```

**Option B: Push to OpenShift Internal Registry**
```bash
# Login and create project
oc login --server=https://your-cluster.com
oc new-project pattern-engine

# Tag for OpenShift registry
podman tag quay.io/rbrhssa/payments-backend:latest \
  image-registry.openshift-image-registry.svc:5000/pattern-engine/backend:latest

podman tag quay.io/rbrhssa/payments-ui:latest \
  image-registry.openshift-image-registry.svc:5000/pattern-engine/ui:latest

# Push to internal registry
podman push image-registry.openshift-image-registry.svc:5000/pattern-engine/backend:latest
podman push image-registry.openshift-image-registry.svc:5000/pattern-engine/ui:latest
```

### Create OpenShift Resources
```yaml
# Save as: openshift-deployment.yaml
---
apiVersion: v1
kind: Pod
metadata:
  name: pattern-engine
  labels:
    app: pattern-engine
spec:
  containers:
  - name: backend
    image: quay.io/rbrhssa/payments-backend:latest
    ports:
    - containerPort: 2024
      protocol: TCP
    env:
    - name: NEO4J_URI
      valueFrom:
        secretKeyRef:
          name: neo4j-credentials
          key: uri
    - name: NEO4J_PASSWORD
      valueFrom:
        secretKeyRef:
          name: neo4j-credentials
          key: password
    livenessProbe:
      httpGet:
        path: /ok
        port: 2024
      initialDelaySeconds: 60
      periodSeconds: 30
    
  - name: ui
    image: quay.io/rbrhssa/payments-ui:latest
    ports:
    - containerPort: 8501
      protocol: TCP
    env:
    - name: PATTERN_ENGINE_API_URL
      value: "http://localhost:2024"
    livenessProbe:
      httpGet:
        path: /_stcore/health
        port: 8501
      initialDelaySeconds: 60
      periodSeconds: 30

---
apiVersion: v1
kind: Service
metadata:
  name: pattern-engine-backend
spec:
  selector:
    app: pattern-engine
  ports:
  - port: 2024
    targetPort: 2024

---
apiVersion: v1
kind: Service
metadata:
  name: pattern-engine-ui
spec:
  selector:
    app: pattern-engine
  ports:
  - port: 8501
    targetPort: 8501

---
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: pattern-engine-ui
spec:
  to:
    kind: Service
    name: pattern-engine-ui
  port:
    targetPort: 8501
  tls:
    termination: edge
```

Apply:
```bash
oc apply -f openshift-deployment.yaml
```

---

## 📈 Performance & Sizing

### Resource Requirements

**Backend Container:**
- CPU: 0.5-2 cores
- Memory: 2-4 GB
- Disk: 10 GB

**UI Container:**
- CPU: 0.25-1 core
- Memory: 512 MB - 1 GB
- Disk: 5 GB

### Scaling
```bash
# Horizontal scaling not supported (stateful agents)
# Vertical scaling: adjust pod resources in OpenShift

# For high load:
# - Deploy multiple pods
# - Use load balancer
# - Consider stateless pattern storage (Redis/PostgreSQL)
```

---

## 🔒 Security

### Image Scanning
```bash
# Scan for vulnerabilities
podman scan quay.io/rbrhssa/payments-backend:latest
podman scan quay.io/rbrhssa/payments-ui:latest

# Or use Quay.io's built-in security scanner
# Visit: https://quay.io/repository/rbrhssa/payments-backend
```

### Non-Root User
Both containers run as UID 1001 (non-root) for OpenShift SCC compliance.

### Network Isolation
- Containers communicate via pod localhost (no external exposure)
- Only published ports (2024, 8501) are accessible from host

---

## 📚 Additional Resources

- **Podman Documentation:** https://docs.podman.io/
- **OpenShift Documentation:** https://docs.openshift.com/
- **LangGraph Deployment:** https://langchain-ai.github.io/langgraph/
- **Streamlit Deployment:** https://docs.streamlit.io/deploy

---

## ✅ Summary

### Local Development
```bash
./build-images.sh       # Build images
./pod-deploy.sh         # Deploy pod locally
./pod-logs.sh           # View logs
open http://localhost:8501
```

### Push to Quay.io
```bash
podman login quay.io    # Authenticate
./push-images.sh        # Push to registry
```

### Deploy from Quay.io (Other Machine)
```bash
./pull-images.sh        # Pull from quay.io
./pod-deploy.sh         # Deploy pod
```

### OpenShift Deployment
```bash
oc login --server=https://your-cluster.com
oc new-project pattern-engine
oc apply -f openshift-deployment.yaml
```

### Clean Up
```bash
podman pod stop pattern-engine-pod
podman pod rm pattern-engine-pod
```

---

## 🌐 Image Registry

**Quay.io Repository:** `quay.io/rbrhssa/payments`

**Images:**
- Backend: `quay.io/rbrhssa/payments-backend:latest`
- UI: `quay.io/rbrhssa/payments-ui:latest`

**Access:**
- Public: Pull without authentication
- Private: Requires `podman login quay.io`

**Your Pattern Engine is now containerized and production-ready!** 🎉

