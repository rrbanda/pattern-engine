#!/bin/bash
# Deploy Pattern Engine Pod configured for OpenShift Neo4j

set -e

# OpenShift Neo4j Configuration
export NEO4J_URI="bolt://payments-db:7687"
export NEO4J_USERNAME="${NEO4J_USERNAME:-neo4j}"
export NEO4J_PASSWORD="${NEO4J_PASSWORD:-payments123}"
export NEO4J_DATABASE="${NEO4J_DATABASE:-payments}"

# LLM Configuration (OpenShift AI)
export OPENAI_API_BASE="${OPENAI_API_BASE:-https://lss-lss.apps.prod.rhoai.rh-aiservices-bu.com/v1/openai/v1}"
export OPENAI_API_KEY="${OPENAI_API_KEY:-not-needed}"
export MODEL_NAME="${MODEL_NAME:-llama-4-scout-17b-16e-w4a16}"

echo "🚀 Deploying with OpenShift Neo4j Configuration"
echo ""
echo "📊 Neo4j Connection:"
echo "  URI: $NEO4J_URI"
echo "  Database: $NEO4J_DATABASE"
echo ""

# Call the main deployment script
./pod-deploy.sh

