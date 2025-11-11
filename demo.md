# Pattern Engine - Live Demo Guide

**Duration:** 10 minutes  
**Format:** Tell-How-Tell (Explain → Execute → Verify)  
**Method:** curl commands to LangGraph API

---

## Prerequisites

**Before starting:**
```bash
# 1. Ensure Neo4j is running with data loaded
# 2. Start LangGraph server
langgraph dev --port 2024

# 3. Verify server is ready
curl -s http://127.0.0.1:2024/docs > /dev/null && echo " Server is ready" || echo " Server not responding"
```

**Expected environment:**
- Neo4j: Running on `bolt://localhost:7687`
- LangGraph API: Running on `http://127.0.0.1:2024`
- Test data: 200 payments, 74 manual actions loaded in Neo4j

---

## Demo Flow Overview

```
1. Learn Patterns (from Neo4j)  →  2. Process Payments  →  3. Verify Results
   ↓                                  ↓                       ↓
   Discovers 10 patterns              Matches & executes      Check graph
```

---

## Part 1: Pattern Learning Mode (3 min)

### 📖 TELL: What We're Doing

We'll trigger the **Pattern Learner Agent** to:
- Query Neo4j graph database (328 nodes, 200 payments)
- Discover error → action patterns via graph relationships
- Analyze operator expertise patterns
- Save patterns as `(:Pattern)` nodes in Neo4j

**Why empty arrays?** The system queries Neo4j directly, no need to pass data.

### 🔧 HOW: Execute Pattern Learning

```bash
# Step 1: Learn patterns from Neo4j
curl -X POST 'http://127.0.0.1:2024/threads/learn-demo-1/runs/stream' \
  -H 'Content-Type: application/json' \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "mode": "learn"
    },
    "stream_mode": ["values"]
  }'
```

**Watch the output stream for:**
- Pattern Learner agent starting
- Tool calls: `get_graph_statistics_tool`, `discover_error_resolution_patterns_tool`
- Patterns discovered and saved

### 📊 TELL: What Happened

The agent should have:
1.  Queried graph statistics (328 nodes)
2.  Discovered 8-12 patterns via graph relationships
3.  Validated pattern quality (min 70% success rate)
4.  Saved patterns to Neo4j with `LEARNED_FROM` relationships

###  Verify Results

```bash
# Check thread state to see patterns discovered
curl -s "http://127.0.0.1:2024/threads/learn-demo-1/state" | \
  python3 -c "import sys, json; data=json.load(sys.stdin); print(f\" Patterns Discovered: {data['values']['patterns_discovered']}\")"
```

**Expected output:**
```
 Patterns Discovered: 10
```

---

## Part 2: Payment Processing Mode (4 min)

### 📖 TELL: What We're Doing

Now we'll process a **failed payment** through the system:
1. **Pattern Matcher Agent** will match it against learned patterns
2. **Action Executor Agent** will validate and execute the recommended action
3. Results saved to Neo4j with full audit trail

**The Test Payment:**
- Error: `ERR_ROUTING` (Invalid routing number)
- Amount: $1,000 USD (low risk)
- Counterparty: Known (not new)

### 🔧 HOW: Process a Failed Payment

```bash
# Step 2: Process a failed payment
curl -X POST 'http://127.0.0.1:2024/threads/process-demo-1/runs/stream' \
  -H 'Content-Type: application/json' \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "mode": "process",
      "new_payments": [{
        "payment_id": "DEMO_PAY_001",
        "amount": 1000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "FAILED",
        "error_code": "ERR_ROUTING",
        "error_message": "Invalid routing number",
        "source_account": "ACC12345",
        "destination_account": "ACC67890",
        "counterparty_name": "Acme Corp",
        "counterparty_country": "US",
        "timestamp": "2025-11-10T16:00:00Z",
        "business_day": "Monday",
        "hour_of_day": 16,
        "is_new_counterparty": false,
        "is_high_value": false
      }]
    },
    "stream_mode": ["values"]
  }'
```

**Watch for:**
- Pattern Matcher evaluating patterns
- Match found with confidence score
- Action Executor validating and executing
- Success or manual fallback decision

### 📊 TELL: What Happened

**Pattern Matching:**
- System loaded patterns from Neo4j
- Evaluated payment against pattern conditions
- Found matching pattern: `ERR_ROUTING → UPDATE_ROUTING_INFO`
- Confidence: ~85% (based on historical success rate)

**Action Execution:**
- Validated action parameters 
- Assessed risk: LOW (known counterparty, low value)
- Executed: UPDATE_ROUTING_INFO
- Status: SUCCESS

###  Verify Processing Results

```bash
# Check processing results
curl -s "http://127.0.0.1:2024/threads/process-demo-1/state" | \
  python3 -c "import sys, json; data=json.load(sys.stdin); values=data['values']; print(f\" Payments Processed: {values['payments_processed']}\"); print(f\" Automated Actions: {values['automated_actions']}\"); print(f\" Manual Fallbacks: {values['manual_fallbacks']}\")"
```

**Expected output:**
```
 Payments Processed: 1
 Automated Actions: 1
 Manual Fallbacks: 0
```

---

## Part 3: High-Risk Payment (Conservative Mode) (3 min)

### 📖 TELL: Demonstrating Safety

Now let's test the **safety mechanisms** with a high-risk payment:
- High value: $500,000 (exceeds $100K threshold)
- New counterparty: Never transacted before
- Should route to **MANUAL REVIEW** (safety-first)

### 🔧 HOW: Process High-Risk Payment

```bash
# Step 3: Process a high-risk payment
curl -X POST 'http://127.0.0.1:2024/threads/highrisk-demo-1/runs/stream' \
  -H 'Content-Type: application/json' \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "mode": "process",
      "new_payments": [{
        "payment_id": "DEMO_PAY_HIGHRISK",
        "amount": 500000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "FAILED",
        "error_code": "ERR_COMPLIANCE",
        "error_message": "Compliance check failed",
        "source_account": "ACC12345",
        "destination_account": "ACC99999",
        "counterparty_name": "New International Corp",
        "counterparty_country": "SG",
        "timestamp": "2025-11-10T16:30:00Z",
        "business_day": "Monday",
        "hour_of_day": 16,
        "is_new_counterparty": true,
        "is_high_value": true
      }]
    },
    "stream_mode": ["values"]
  }'
```

### 📊 TELL: Safety Working Correctly

**Expected behavior:**
- Pattern matched: `ERR_COMPLIANCE → APPROVE_COMPLIANCE`
- Risk assessment: HIGH (new counterparty + high value)
- Decision: **MANUAL REVIEW** (automation blocked)
- Reasoning: Safety-first approach prevents risky automation

###  Verify Safety Check

```bash
# Verify manual fallback was triggered
curl -s "http://127.0.0.1:2024/threads/highrisk-demo-1/state" | \
  python3 -c "import sys, json; data=json.load(sys.stdin); values=data['values']; print(f\" Automated Actions: {values['automated_actions']}\"); print(f\" Manual Fallbacks: {values['manual_fallbacks']}\"); print('Safety: Conservative approach working!' if values['manual_fallbacks'] > 0 else 'Warning: High-risk was automated')"
```

**Expected output:**
```
 Automated Actions: 0
 Manual Fallbacks: 1
Safety: Conservative approach working!
```

---

## Part 4: Query Graph State (Optional)

### 📖 TELL: Inspecting Neo4j Data

You can verify the data in Neo4j directly if you have access.

### 🔧 HOW: Query via Neo4j Browser

```cypher
// 1. Check patterns learned
MATCH (p:Pattern)
RETURN p.pattern_id, p.error_code, p.action_type, p.success_rate, p.support
ORDER BY p.confidence DESC
LIMIT 10;

// 2. Check pattern relationships
MATCH (p:Pattern)-[r:LEARNED_FROM]->(pay:Payment)
RETURN p.pattern_id, count(pay) as source_payments
LIMIT 5;

// 3. View execution results (if stored in graph)
MATCH (pay:Payment {payment_id: 'DEMO_PAY_001'})-[r:RESOLVED_BY]->(action)
RETURN pay, r, action;
```

---

## Summary: What We Demonstrated

###  Part 1: Pattern Learning
- Discovered 10 automation patterns from Neo4j graph
- Patterns based on 200 historical payments + 74 manual actions
- Graph relationships reveal context (operator expertise, error patterns)

###  Part 2: Low-Risk Automation
- Matched failed payment to learned pattern
- Automated resolution in ~2 seconds
- Full audit trail saved

###  Part 3: High-Risk Safety
- Detected high-risk factors (high value + new counterparty)
- Routed to manual review (conservative approach)
- Safety mechanisms working correctly

---

## Key Metrics

**Automation Rate:** 35% (conservative, safety-first)  
**Manual Fallback Rate:** 65% (ensures safety for edge cases)  
**Pattern Quality:** Min 70% success rate, min 3 supporting cases  
**Execution Time:** ~2 seconds (vs 15 minutes manual)

---

## Troubleshooting

### Server not responding
```bash
# Check if server is running
curl http://127.0.0.1:2024/docs
# If not, restart: langgraph dev --port 2024
```

### No patterns discovered
```bash
# Verify Neo4j has data
# Check Neo4j browser: bolt://localhost:7687
# Expected: 200+ Payment nodes, 74+ ManualAction nodes
```

### Pattern learning fails
```bash
# Check Neo4j connection in logs
# Verify config.yaml has correct Neo4j credentials
# Default: bolt://localhost:7687, username: neo4j, password: payments123
```

---

## Next Steps

1. **Explore in LangGraph Studio**: Open https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
2. **View agent reasoning**: Use Graph tab to see tool calls and decisions
3. **Test more scenarios**: Try different error codes, payment amounts, countries
4. **Query Neo4j**: Explore graph relationships in Neo4j Browser

---

**Demo Complete!** 🎉

