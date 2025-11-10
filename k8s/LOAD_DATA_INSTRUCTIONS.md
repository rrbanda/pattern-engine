# Load Data into Neo4j from OpenShift

## Problem
- Neo4j bolt port (7687) is not externally accessible from outside the cluster
- Need to load CSV data into Neo4j graph from local machine or CI/CD pipeline

## Solution
Run a Kubernetes Job **inside the cluster** that has internal bolt access.

---

## Option 1: Quick Test (Recommended for Demo)

### Step 1: Build container with data
```bash
# From project root
podman build -t pattern-engine:data-loader -f Containerfile .

# Tag for registry
podman tag pattern-engine:data-loader ghcr.io/rrbanda/pattern-engine:data-loader

# Push to registry
podman push ghcr.io/rrbanda/pattern-engine:data-loader
```

### Step 2: Create and run the Job
```bash
# Apply the job
oc apply -f k8s/neo4j-data-loader-job.yaml

# Watch the job
oc get jobs -n payments -w

# Check logs
oc logs -n payments job/neo4j-data-loader -f
```

### Step 3: Verify data loaded
```bash
# Port-forward to Neo4j Browser
oc port-forward -n payments svc/payments-db-http 7474:7474

# Open browser: http://localhost:7474
# Login: neo4j / payments123
# Run: MATCH (n) RETURN labels(n), count(*)
```

---

## Option 2: Load from Local Machine (If Bolt is Exposed)

If you expose the Neo4j bolt port externally:

```bash
# Expose bolt port
oc expose svc/payments-db --port=7687 --name=payments-db-bolt -n payments

# Create route
oc create route passthrough payments-db-bolt --service=payments-db-bolt -n payments

# Get route
oc get route -n payments payments-db-bolt

# Update NEO4J_URI and run locally
export NEO4J_URI="bolt://ROUTE_HOST:7687"
python scripts/load_data_to_neo4j.py
```

---

## Option 3: Use Neo4j Browser (Manual)

### Step 1: Port-forward to Neo4j
```bash
oc port-forward -n payments svc/payments-db-http 7474:7474
```

### Step 2: Open Neo4j Browser
http://localhost:7474

### Step 3: Run Cypher to create sample data
```cypher
// Create sample Payment
CREATE (p:Payment {
  payment_id: 'PAY-001',
  amount: 50000.0,
  currency: 'USD',
  status: 'FAILED',
  timestamp: datetime(),
  payment_type: 'SWIFT'
})

// Create ErrorType
CREATE (e:ErrorType {
  error_code: 'ERR_ROUTING',
  description: 'Unable to determine routing path'
})

// Create relationship
MATCH (p:Payment {payment_id: 'PAY-001'})
MATCH (e:ErrorType {error_code: 'ERR_ROUTING'})
CREATE (p)-[:HAS_ERROR]->(e)

RETURN p, e
```

---

## Option 4: Port-Forward for Local Development

Use port-forward to load data from your local machine:

```bash
# In one terminal, port-forward Neo4j bolt port
oc port-forward -n payments svc/payments-db 7687:7687

# In another terminal, run the data loader
cd /path/to/pattern-engine
source venv/bin/activate
export NEO4J_URI="bolt://localhost:7687"
export NEO4J_USERNAME="neo4j"
export NEO4J_PASSWORD="payments123"
python scripts/load_data_to_neo4j.py
```

**Note:** Keep the port-forward running while loading data.

---

## Verification Queries

After loading data, verify in Neo4j Browser:

```cypher
// Count all nodes
MATCH (n) RETURN labels(n) as type, count(*) as count

// Show Payment → Error relationships
MATCH (p:Payment)-[:HAS_ERROR]->(e:ErrorType)
RETURN p.payment_id, e.error_code LIMIT 10

// Show error resolution patterns
MATCH (e:ErrorType)-[r:TYPICALLY_RESOLVED_WITH]->(a:ActionType)
RETURN e.error_code, a.type, r.success_rate, r.count
ORDER BY r.success_rate DESC

// Show operator expertise
MATCH (o:Operator)-[exp:EXPERT_IN]->(e:ErrorType)
RETURN o.name, e.error_code, exp.success_rate, exp.cases_handled
ORDER BY exp.success_rate DESC
```

---

## Troubleshooting

### Job fails with connection timeout
```bash
# Check if Neo4j service is accessible
oc get svc -n payments payments-db

# Test from within cluster
oc run -it --rm debug --image=curlimages/curl --restart=Never -n payments -- \
  sh -c "curl -v telnet://payments-db:7687"
```

### Job fails with authentication error
```bash
# Verify credentials
oc get statefulset/payments-db -n payments -o yaml | grep NEO4J_AUTH

# Should show: neo4j/payments123
```

### Data not appearing
```bash
# Check if job completed successfully
oc get job/neo4j-data-loader -n payments
oc logs job/neo4j-data-loader -n payments

# Verify database name
# Make sure job uses database: "payments"
```

---

## Recommended: Option 1 (Kubernetes Job)

This is the cleanest approach for a production demo:
1. Runs inside cluster (has bolt access)
2. Automated and repeatable
3. Logs are captured
4. Can be part of CI/CD pipeline
5. No manual steps required

Run:
```bash
# Build and push container
make build-and-push  # Or manual podman commands

# Apply job
oc apply -f k8s/neo4j-data-loader-job.yaml

# Watch progress
oc logs -f job/neo4j-data-loader -n payments
```

Done! 🚀

