# Pattern Engine - Demo Quick Start

**⏱️ 5 Minute Demo** | **Using curl commands**

---

## Prerequisites

```bash
# 1. Start LangGraph server
langgraph dev --port 2024

# 2. Verify ready
curl -s http://127.0.0.1:2024/docs > /dev/null && echo " Ready!" || echo " Not ready"
```

---

## Demo Commands (Copy & Paste)

### Step 1: Learn Patterns (30 seconds)

```bash
curl -X POST 'http://127.0.0.1:2024/threads/quick-learn/runs/stream' \
  -H 'Content-Type: application/json' \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {"mode": "learn"},
    "stream_mode": ["values"]
  }'
```

**Expected:** Discovers ~10 patterns from Neo4j

---

### Step 2: Process Payment (30 seconds)

```bash
curl -X POST 'http://127.0.0.1:2024/threads/quick-process/runs/stream' \
  -H 'Content-Type: application/json' \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "mode": "process",
      "new_payments": [{
        "payment_id": "QUICK_DEMO",
        "amount": 1000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "FAILED",
        "error_code": "ERR_ROUTING",
        "error_message": "Invalid routing",
        "source_account": "ACC001",
        "destination_account": "ACC002",
        "counterparty_name": "Acme Corp",
        "counterparty_country": "US",
        "timestamp": "2025-11-10T10:00:00Z",
        "business_day": "Monday",
        "hour_of_day": 10,
        "is_new_counterparty": false,
        "is_high_value": false
      }]
    },
    "stream_mode": ["values"]
  }'
```

**Expected:** Automated execution in ~2 seconds

---

### Step 3: Verify Results

```bash
# Check patterns discovered
curl -s "http://127.0.0.1:2024/threads/quick-learn/state" | \
  python3 -c "import sys, json; print(f' Patterns: {json.load(sys.stdin)[\"values\"][\"patterns_discovered\"]}')"

# Check automation result
curl -s "http://127.0.0.1:2024/threads/quick-process/state" | \
  python3 -c "import sys, json; v=json.load(sys.stdin)['values']; print(f' Automated: {v[\"automated_actions\"]}, Manual: {v[\"manual_fallbacks\"]}')"
```

---

## Full Demo

For detailed walkthrough with explanations, see **[demo.md](demo.md)**

---

## LangGraph Studio

Open: https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024

Use **"Graph"** tab (not Chat) to visualize execution.

---

**Demo Complete!** 🚀

