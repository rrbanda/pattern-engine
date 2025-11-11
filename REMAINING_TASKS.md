# Remaining Tasks to Complete Anomaly Detection Use Case

## 🎯 Original Use Case
"Develop an AI powered anomaly engine to monitor outgoing payments and automatically flag transactions that deviate from normal patterns. The system will analyze historical payment behavior, such as transaction sizes, frequencies, destinations, currencies and timing, to detect activity that could indicate operational errors, fraud or system misconfiguration."

---

## ✅ Completed So Far

1. ✅ **Enhanced Data Generation**
   - 600 historical payments (6 months)
   - 100 counterparty profiles with behavioral patterns
   - 50 source account profiles
   - 138 baselines computed in Neo4j
   - Sanctioned entities for compliance

2. ✅ **Anomaly Detector Agent Created**
   - 4 tools: sanctions check, baseline retrieval, anomaly scoring, risk assessment
   - Integrated into workflow
   - Prompt in config.yaml
   - Tested and working

3. ✅ **Graph State Updated**
   - Added `high_risk_payments` field
   - Added `anomaly_detection_results` field
   - Added metrics tracking

4. ✅ **Workflow Integration**
   - Anomaly detector runs FIRST in process mode
   - Routes high-risk payments to manual review
   - Routes safe payments to pattern matcher

---

## ❌ Critical Gaps (Must Fix)

### **GAP 1: Pattern Matcher Expects Error Codes** 🔴 HIGH PRIORITY

**Issue:** Pattern matcher assumes all incoming payments have `error_code`, but COMPLETED payments don't.

**Current Code:**
```python
# src/agents/pattern_matcher/agent.py:85
- Error: {current_payment.error_code or 'None'}
- Error Message: {current_payment.error_message or 'None'}
```

**Fix Options:**

**Option A (Quick):** Skip pattern matching for COMPLETED payments
```python
# In pattern_matcher_node
if current_payment.status == "COMPLETED" and not current_payment.error_code:
    # Mark as processed successfully
    return {
        "payments_processed": state.payments_processed + 1,
        "current_payment_index": state.current_payment_index + 1,
        "next_node": "pattern_matcher" if more_payments else "END"
    }
```

**Option B (Proper):** Make pattern matcher handle both scenarios
```python
# Update prompt to handle both:
if current_payment.error_code:
    # Existing logic for failed payments
else:
    # New logic: payment passed anomaly detection, mark as processed
```

**Recommended:** Option A for now, Option B later

**Effort:** 30 minutes

---

### **GAP 2: Workflow Routing After Anomaly Detection** 🔴 HIGH PRIORITY

**Issue:** Safe payments from anomaly detector go to pattern_matcher, which expects failed payments.

**Current Flow:**
```
Anomaly Detector → safe_payments → Pattern Matcher (expects errors) ❌
```

**Better Flow:**
```
Anomaly Detector → safe_payments (COMPLETED) → Mark processed → Next payment
                 → safe_payments (FAILED) → Pattern Matcher → Action Executor
                 → high_risk payments → END (manual review)
```

**Fix:** Update `route_after_anomaly_detector` to check payment status

```python
def route_after_anomaly_detector(state: GraphState) -> Literal["pattern_matcher", "__end__"]:
    """Route based on payment status after anomaly detection."""
    if not state.new_payments:
        return END
    
    # Check if any payments have errors (need pattern matching)
    has_errors = any(p.error_code for p in state.new_payments)
    
    if has_errors:
        return "pattern_matcher"  # Failed payments need remediation
    else:
        # All COMPLETED, mark as processed and end
        return END
```

**Effort:** 1 hour

---

### **GAP 3: Documentation Update** 🟡 MEDIUM PRIORITY

**Issue:** README still says "failed payment transactions" only

**Fix:** Update README to reflect dual purpose:
1. **Proactive Anomaly Detection** (before processing)
   - Analyze ALL incoming payments
   - Flag suspicious patterns
   - Block sanctioned entities
   
2. **Reactive Failure Remediation** (after failure)
   - Learn from historical failures
   - Auto-fix known error patterns
   - Reduce manual intervention

**Effort:** 1-2 hours

---

### **GAP 4: End-to-End Testing** 🟡 MEDIUM PRIORITY

**Missing Test Scenarios:**

1. **Scenario 1: Normal COMPLETED Payment**
   - Input: $5K payment to known counterparty
   - Expected: Anomaly detector passes → Mark processed → END
   - Current: Goes to pattern matcher (breaks)

2. **Scenario 2: Anomalous COMPLETED Payment**
   - Input: $150K payment at 2 AM to new counterparty
   - Expected: Anomaly detector flags → Manual review
   - Current: Works ✅

3. **Scenario 3: FAILED Payment (Existing Flow)**
   - Input: Payment with ERR_ROUTING
   - Expected: Anomaly detector passes → Pattern matcher → Action executor
   - Current: Should work but untested

4. **Scenario 4: Mixed Batch**
   - Input: 5 COMPLETED, 2 FAILED, 1 high-risk
   - Expected: Route each correctly
   - Current: Unclear

**Fix:** Create test suite

**Effort:** 2-3 hours

---

### **GAP 5: Agent Mode Handling** 🟢 LOW PRIORITY

**Issue:** Anomaly detector runs in "process" mode only, not in "learn" mode

**Current:**
```python
def route_after_start(state: GraphState):
    if state.mode == "process" and state.anomaly_detection_enabled:
        return "anomaly_detector"
    return "pattern_learner"  # Learn mode
```

**Question:** Should anomaly detector also run in "learn" mode to understand baselines?

**Fix:** Clarify the two modes:
- **Learn mode:** Build patterns from historical data (no anomaly detection)
- **Process mode:** Process new payments (with anomaly detection)

**Effort:** 1 hour

---

## 🚀 Recommended Fix Order

### **Phase 1: Critical Fixes (4 hours)**
1. ✅ Fix pattern matcher to handle COMPLETED payments (30 min)
2. ✅ Fix workflow routing after anomaly detection (1 hour)
3. ✅ Create basic end-to-end test (2 hours)
4. ✅ Test and validate full flow (30 min)

### **Phase 2: Polish (3 hours)**
5. Update README and documentation (2 hours)
6. Add comprehensive test scenarios (1 hour)

---

## 📊 Current System State

### **What Works:**
✅ Anomaly detector analyzes payments  
✅ Computes Z-scores from Neo4j baselines  
✅ Flags high-risk payments  
✅ Checks sanctioned entities  
✅ Integrates into workflow  

### **What's Broken:**
❌ COMPLETED payments can't flow through pattern matcher  
❌ Workflow routing assumes all payments have errors  
❌ No test coverage for normal payments  

### **What's Missing:**
⚠️ Clear separation of anomaly detection vs. failure remediation  
⚠️ Documentation on dual-purpose system  
⚠️ Learning from anomaly patterns (future enhancement)  

---

## 💡 Design Decision Needed

**Question for User:**

The system now has TWO purposes:

**Purpose 1: Proactive Anomaly Detection** (NEW)
- Runs on ALL incoming payments
- Flags suspicious patterns BEFORE processing
- Uses statistical baselines

**Purpose 2: Reactive Failure Remediation** (EXISTING)
- Runs on FAILED payments
- Learns error→action patterns
- Auto-fixes known failures

**Should these be:**
- **Option A:** Sequential (anomaly detector → then pattern matcher for failures) ← Current
- **Option B:** Parallel (two separate workflows)
- **Option C:** Integrated (single agent does both)

**Recommendation:** Option A (current approach) but needs fixes above.

---

## 🎯 Definition of Done

System will be "complete" when:

1. ✅ Normal COMPLETED payment flows through without errors
2. ✅ Anomalous COMPLETED payment gets flagged for review
3. ✅ FAILED payment gets pattern matched and auto-fixed
4. ✅ Mixed batch of payments routes correctly
5. ✅ README reflects both use cases
6. ✅ Test coverage for all scenarios

**Estimated Total Effort:** 7-10 hours to complete all gaps.

---

## 📞 Next Steps

**Immediate:**
1. Decide on design approach (Option A recommended)
2. Fix pattern matcher to skip COMPLETED payments without errors
3. Test end-to-end flow

**Then:**
4. Update documentation
5. Add comprehensive tests
6. Deploy and monitor

Ready to proceed with fixes?

