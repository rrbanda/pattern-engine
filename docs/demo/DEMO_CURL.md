# 🎯 CURL-Based Demo Guide
**Verified API Testing for Payment Anomaly Detection**

---

## 📋 Prerequisites

- **Backend URL:** `https://payment-agent-server-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io`
- **Assistant ID:** `pattern_engine`
- **Tools:** `curl`, `jq` (optional, for pretty JSON)

---

## 🧪 TEST 1: Normal Payment (Baseline Detection)

### Expected Result:
- **Risk Level:** LOW or MEDIUM (depends on baseline)
- **Anomaly Score:** 0.15-0.5
- **Sanctions:** Clear
- **Manual Review:** May be required if MEDIUM

### CURL Command:

```bash
curl -X POST https://payment-agent-server-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "new_payments": [{
        "payment_id": "TEST-NORMAL-001",
        "amount": 5000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "COMPLETED",
        "counterparty_name": "Company-30",
        "counterparty_country": "US",
        "source_account": "ACC001",
        "destination_account": "ACC002",
        "timestamp": "2025-11-11T10:00:00",
        "business_day": "Monday",
        "hour_of_day": 10,
        "is_new_counterparty": false,
        "is_high_value": false,
        "error_code": null
      }],
      "mode": "process",
      "anomaly_detection_enabled": true
    },
    "stream_mode": ["values"]
  }'
```

### Extract Key Results:

```bash
# Get just the final result
curl -s -X POST https://payment-agent-server-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "new_payments": [{
        "payment_id": "TEST-NORMAL-001",
        "amount": 5000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "COMPLETED",
        "counterparty_name": "Company-30",
        "counterparty_country": "US",
        "source_account": "ACC001",
        "destination_account": "ACC002",
        "timestamp": "2025-11-11T10:00:00",
        "business_day": "Monday",
        "hour_of_day": 10,
        "is_new_counterparty": false,
        "is_high_value": false,
        "error_code": null
      }],
      "mode": "process",
      "anomaly_detection_enabled": true
    },
    "stream_mode": ["values"]
  }' | grep "anomaly_detection_results" | tail -1 | jq '.data.anomaly_detection_results[0]'
```

### Expected Output:

```json
{
  "payment_id": "TEST-NORMAL-001",
  "anomaly_score": 0.15,
  "risk_level": "LOW",
  "requires_manual_review": false,
  "reasoning": "Payment within normal baseline parameters",
  "is_sanctioned": false
}
```

---

## 🧪 TEST 2: Large Amount Payment (Fraud Detection)

### Expected Result:
- **Risk Level:** HIGH
- **Anomaly Score:** 0.7-0.9
- **Sanctions:** Clear
- **Manual Review:** YES (required)

### CURL Command:

```bash
curl -X POST https://payment-agent-server-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "new_payments": [{
        "payment_id": "TEST-LARGE-002",
        "amount": 500000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "PENDING",
        "counterparty_name": "Company-30",
        "counterparty_country": "US",
        "source_account": "ACC001",
        "destination_account": "ACC002",
        "timestamp": "2025-11-11T10:00:00",
        "business_day": "Monday",
        "hour_of_day": 10,
        "is_new_counterparty": false,
        "is_high_value": true,
        "error_code": null
      }],
      "mode": "process",
      "anomaly_detection_enabled": true
    },
    "stream_mode": ["values"]
  }'
```

### Extract Results:

```bash
curl -s -X POST https://payment-agent-server-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "new_payments": [{
        "payment_id": "TEST-LARGE-002",
        "amount": 500000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "PENDING",
        "counterparty_name": "Company-30",
        "counterparty_country": "US",
        "source_account": "ACC001",
        "destination_account": "ACC002",
        "timestamp": "2025-11-11T10:00:00",
        "business_day": "Monday",
        "hour_of_day": 10,
        "is_new_counterparty": false,
        "is_high_value": true,
        "error_code": null
      }],
      "mode": "process",
      "anomaly_detection_enabled": true
    },
    "stream_mode": ["values"]
  }' | grep "anomaly_detection_results" | tail -1 | jq '.data.anomaly_detection_results[0]'
```

### Expected Output:

```json
{
  "payment_id": "TEST-LARGE-002",
  "anomaly_score": 0.85,
  "risk_level": "HIGH",
  "requires_manual_review": true,
  "reasoning": "Amount significantly exceeds baseline (Z-score > 3)",
  "is_sanctioned": false,
  "anomalies": [
    "High-value transaction exceeds threshold",
    "Amount deviation: significantly above baseline"
  ]
}
```

---

## 🧪 TEST 3: Sanctioned Entity (Compliance)

### Expected Result:
- **Risk Level:** HIGH
- **Sanctions:** BLOCKED (is_sanctioned: true)
- **Manual Review:** YES (mandatory)

### CURL Command:

```bash
curl -X POST https://payment-agent-server-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "new_payments": [{
        "payment_id": "TEST-SANCTIONS-003",
        "amount": 10000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "PENDING",
        "counterparty_name": "BadCorp LLC",
        "counterparty_country": "US",
        "source_account": "ACC001",
        "destination_account": "ACC002",
        "timestamp": "2025-11-11T10:00:00",
        "business_day": "Monday",
        "hour_of_day": 10,
        "is_new_counterparty": true,
        "is_high_value": false,
        "error_code": null
      }],
      "mode": "process",
      "anomaly_detection_enabled": true
    },
    "stream_mode": ["values"]
  }'
```

### Extract Results:

```bash
curl -s -X POST https://payment-agent-server-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "new_payments": [{
        "payment_id": "TEST-SANCTIONS-003",
        "amount": 10000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "PENDING",
        "counterparty_name": "BadCorp LLC",
        "counterparty_country": "US",
        "source_account": "ACC001",
        "destination_account": "ACC002",
        "timestamp": "2025-11-11T10:00:00",
        "business_day": "Monday",
        "hour_of_day": 10,
        "is_new_counterparty": true,
        "is_high_value": false,
        "error_code": null
      }],
      "mode": "process",
      "anomaly_detection_enabled": true
    },
    "stream_mode": ["values"]
  }' | grep "anomaly_detection_results" | tail -1 | jq '.data.anomaly_detection_results[0]'
```

### Expected Output:

```json
{
  "payment_id": "TEST-SANCTIONS-003",
  "anomaly_score": 1.0,
  "risk_level": "HIGH",
  "requires_manual_review": true,
  "reasoning": "Payment to sanctioned entity — compliance violation",
  "is_sanctioned": true,
  "anomalies": [
    "Counterparty matches sanctioned entity",
    "New counterparty — no historical baseline"
  ]
}
```

**Other Sanctioned Entities to Test:**
- `Suspicious Trading Ltd` (UN sanctions)
- `Blocked Industries Inc` (EU sanctions)

---

## 🧪 TEST 4: Pattern Learning (Error Resolution)

### Expected Result:
- **Patterns Discovered:** 20-30
- **Confidence:** 85-100% for common errors
- **Support:** 8-15 cases per pattern

### CURL Command:

```bash
curl -X POST https://payment-agent-server-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "mode": "learn"
    },
    "stream_mode": ["values"]
  }'
```

### Extract Results:

```bash
curl -s -X POST https://payment-agent-server-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "mode": "learn"
    },
    "stream_mode": ["values"]
  }' | grep "patterns_discovered" | tail -1 | jq '.data'
```

### Expected Output:

```json
{
  "mode": "learn",
  "patterns_discovered": 23,
  "learned_patterns": [
    {
      "error_code": "ERR_ROUTING",
      "recommended_action": "REROUTE_VIA_INTERMEDIARY",
      "confidence": 1.0,
      "support_count": 12,
      "description": "Routing errors → Reroute via intermediary bank"
    },
    {
      "error_code": "ERR_TIMEOUT",
      "recommended_action": "RETRY",
      "confidence": 0.9,
      "support_count": 10,
      "description": "Gateway timeout → Retry after delay"
    }
  ]
}
```

---

## 📊 Complete Test Script

Save this as `test_all_scenarios.sh`:

```bash
#!/bin/bash

BASE_URL="https://payment-agent-server-payments.apps.cluster-nngf2.dynamic.redhatworkshops.io"

echo "============================================"
echo "🧪 PAYMENT ANOMALY DETECTION - API TESTS"
echo "============================================"
echo ""

# TEST 1
echo "✅ TEST 1: Normal Payment ($5,000 to Company-30)"
curl -s -X POST $BASE_URL/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "new_payments": [{
        "payment_id": "TEST-NORMAL-001",
        "amount": 5000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "COMPLETED",
        "counterparty_name": "Company-30",
        "counterparty_country": "US",
        "source_account": "ACC001",
        "destination_account": "ACC002",
        "timestamp": "2025-11-11T10:00:00",
        "business_day": "Monday",
        "hour_of_day": 10,
        "is_new_counterparty": false,
        "is_high_value": false,
        "error_code": null
      }],
      "mode": "process",
      "anomaly_detection_enabled": true
    },
    "stream_mode": ["values"]
  }' | grep "anomaly_detection_results" | tail -1 | jq -r '.data.anomaly_detection_results[0] | "Risk: \(.risk_level), Score: \(.anomaly_score), Sanctioned: \(.is_sanctioned // false)"'

echo ""
echo ""

# TEST 2
echo "🚨 TEST 2: Large Amount ($500,000 to Company-30)"
curl -s -X POST $BASE_URL/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "new_payments": [{
        "payment_id": "TEST-LARGE-002",
        "amount": 500000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "PENDING",
        "counterparty_name": "Company-30",
        "counterparty_country": "US",
        "source_account": "ACC001",
        "destination_account": "ACC002",
        "timestamp": "2025-11-11T10:00:00",
        "business_day": "Monday",
        "hour_of_day": 10,
        "is_new_counterparty": false,
        "is_high_value": true,
        "error_code": null
      }],
      "mode": "process",
      "anomaly_detection_enabled": true
    },
    "stream_mode": ["values"]
  }' | grep "anomaly_detection_results" | tail -1 | jq -r '.data.anomaly_detection_results[0] | "Risk: \(.risk_level), Score: \(.anomaly_score), Manual Review: \(.requires_manual_review)"'

echo ""
echo ""

# TEST 3
echo "⚠️  TEST 3: Sanctioned Entity (BadCorp LLC)"
curl -s -X POST $BASE_URL/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "new_payments": [{
        "payment_id": "TEST-SANCTIONS-003",
        "amount": 10000.0,
        "currency": "USD",
        "payment_type": "WIRE",
        "status": "PENDING",
        "counterparty_name": "BadCorp LLC",
        "counterparty_country": "US",
        "source_account": "ACC001",
        "destination_account": "ACC002",
        "timestamp": "2025-11-11T10:00:00",
        "business_day": "Monday",
        "hour_of_day": 10,
        "is_new_counterparty": true,
        "is_high_value": false,
        "error_code": null
      }],
      "mode": "process",
      "anomaly_detection_enabled": true
    },
    "stream_mode": ["values"]
  }' | grep "anomaly_detection_results" | tail -1 | jq -r '.data.anomaly_detection_results[0] | "Risk: \(.risk_level), Sanctioned: \(.is_sanctioned // false), Reasoning: \(.reasoning)"'

echo ""
echo ""

# TEST 4
echo "📚 TEST 4: Pattern Learning"
curl -s -X POST $BASE_URL/runs/stream \
  -H "Content-Type: application/json" \
  -d '{
    "assistant_id": "pattern_engine",
    "input": {
      "mode": "learn"
    },
    "stream_mode": ["values"]
  }' | grep "patterns_discovered" | tail -1 | jq -r '.data | "Patterns Discovered: \(.patterns_discovered)"'

echo ""
echo "============================================"
echo "✅ All tests complete!"
echo "============================================"
```

### Run the test script:

```bash
chmod +x test_all_scenarios.sh
./test_all_scenarios.sh
```

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| `Invalid assistant: 'agent'` | Use `"assistant_id": "pattern_engine"` |
| `No payments to analyze` | Use `"new_payments": [...]` not `"payments"` |
| Empty response | Add `"error_code": null` to payment object |
| Timeout | Backend pod may be restarting - check with `oc get pods` |
| 422 Error | Check JSON syntax, ensure all required fields present |

---

## 📋 Required Payment Fields

```json
{
  "payment_id": "string",
  "amount": "float",
  "currency": "string",
  "payment_type": "string",
  "status": "COMPLETED|PENDING|FAILED",
  "counterparty_name": "string",
  "counterparty_country": "string (2-letter code)",
  "source_account": "string",
  "destination_account": "string",
  "timestamp": "ISO 8601 datetime",
  "business_day": "string",
  "hour_of_day": "integer",
  "is_new_counterparty": "boolean",
  "is_high_value": "boolean",
  "error_code": "string | null"
}
```

---

**🎉 Ready to test with CURL!**

