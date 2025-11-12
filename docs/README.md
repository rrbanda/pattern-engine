# Documentation Index

This directory contains all project documentation organized by category.

## 📁 Directory Structure

### `/architecture`
System architecture and design documentation:
- `SEQUENCE_DIAGRAMS.md` - Mermaid sequence diagrams for all workflows

### `/deployment`
Container and OpenShift deployment documentation:
- `CONTAINER_DEPLOYMENT.md` - Complete containerization guide with Podman

### `/demo`
Demo guides and scenarios:
- `demo.md` - Interactive UI demo guide (Tell-Show-Tell format)
- `DEMO_CURL.md` - CURL-verified API testing scenarios
- `UI_DEMO_GUIDE.md` - Exact step-by-step UI data entry instructions

### `/database`
Neo4j graph database documentation:
- `NEO4J_QUERIES.md` - Essential Cypher queries for data verification
- `NEO4J_VISUALIZATIONS.md` - Stunning graph visualization queries for demos
- `NEO4J_GRAPH_SCHEMA.md` - Complete graph schema documentation

## 🚀 Quick Links

### Getting Started
1. Read main [README.md](../README.md) in project root
2. Follow [deployment guide](deployment/CONTAINER_DEPLOYMENT.md)
3. Load data using [scripts/data/load_data_to_neo4j.py](../scripts/data/load_data_to_neo4j.py)

### Running Demos
1. UI Demo: See [UI_DEMO_GUIDE.md](demo/UI_DEMO_GUIDE.md)
2. API Demo: See [DEMO_CURL.md](demo/DEMO_CURL.md)
3. Full Demo: See [demo.md](demo/demo.md)

### Database Access
1. Queries: [NEO4J_QUERIES.md](database/NEO4J_QUERIES.md)
2. Visualizations: [NEO4J_VISUALIZATIONS.md](database/NEO4J_VISUALIZATIONS.md)

## 📜 Scripts

All scripts are located in `/scripts` directory:
- `/scripts/deployment` - Container build/deploy scripts
- `/scripts/server` - Server startup scripts
- `/scripts/data` - Data loading and generation scripts
