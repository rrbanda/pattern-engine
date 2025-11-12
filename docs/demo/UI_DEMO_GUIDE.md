# UI Demo Guide - Exact Data Entry Instructions

This guide provides **exact step-by-step instructions** for what data to enter in the Streamlit UI for each demo scenario.

---

## 🎯 Quick Reference

| Scenario | Counterparty | Amount | Expected Result |
|----------|--------------|--------|-----------------|
| 1. Normal Payment | Company-30 | $5,000 | ✅ LOW/MEDIUM risk |
| 2. Large Amount (Fraud) | Company-30 | $500,000 | 🚨 HIGH risk |
| 3. Sanctions | BadCorp LLC | $10,000 | ⚠️ BLOCKED |
| 4. Pattern Learning | (Different page) | N/A | 14 patterns discovered |
| 5. System Overview | (Home page) | N/A | 600 payments monitored |

---

## 📋 SCENARIO 1: Normal Payment (Baseline Detection)

**Goal:** Show that normal payments are automatically approved

### Option A: Load from Database (Recommended)

1. Navigate to **"🔍 Process Payment"** page
2. Select **"💾 Load from Database"**
3. Choose ANY payment for **"Company-30"** from the dropdown
4. Keep all values as-is
5. Click **"🔍 Analyze for Anomalies"**

### Option B: Enter Manually

1. Navigate to **"🔍 Process Payment"** page
2. Select **"📝 Enter Manually"**
3. Enter these values:

```
Payment ID:          TEST-NORMAL-001
Amount ($):          5000
Currency:            USD
Payment Type:        WIRE
Status:              COMPLETED
Counterparty:        Company-30
Country:             US
Source Account:      ACC001
Destination Account: ACC002
☐ New Counterparty   (unchecked)
☐ High Value         (unchecked)
```

4. Click **"🔍 Analyze for Anomalies"**

### Expected Result:

```
✅ Risk Level: LOW or MEDIUM
✅ Anomaly Score: 0.15 - 0.5
✅ Sanctions: Clear
✅ Manual Review: NO (if LOW) or YES (if MEDIUM)
✅ Reasoning: "Payment characteristics within normal baseline parameters"
```

---

## 📋 SCENARIO 2: Large Amount Detection (Fraud Prevention)

**Goal:** Show that suspicious large amounts are flagged

### Recommended Approach (Smooth Demo Flow)

**Start from Scenario 1, then modify:**

1. After completing Scenario 1, stay on the same page
2. Change ONLY these fields:
   - **Amount ($):** `500000` (type this directly)
   - **☑ High Value (>$100K):** Check this box
3. Keep everything else the same (Company-30, etc.)
4. Click **"🔍 Analyze for Anomalies"** again

**This creates a dramatic "before and after" effect!**

### Alternative: Enter Manually

1. Select **"📝 Enter Manually"**
2. Enter these values:

```
Payment ID:          TEST-FRAUD-001
Amount ($):          500000          ← KEY DIFFERENCE!
Currency:            USD
Payment Type:        WIRE
Status:              PENDING
Counterparty:        Company-30
Country:             US
Source Account:      ACC001
Destination Account: ACC002
☐ New Counterparty   (unchecked)
☑ High Value         (checked)       ← CHECK THIS!
```

3. Click **"🔍 Analyze for Anomalies"**

### Expected Result:

```
🚨 Risk Level: HIGH
🚨 Anomaly Score: 0.85+
✅ Sanctions: Clear
🚨 Manual Review: YES
🚨 Detected Anomalies: "Amount deviation: significantly exceeds baseline"
🚨 Reasoning: "Payment amount significantly exceeds counterparty baseline"
```

---

## 📋 SCENARIO 3: Sanctions Screening (Compliance)

**Goal:** Show that payments to sanctioned entities are blocked

### Must Use "Enter Manually"

(BadCorp LLC is not in the database, so you can't load it)

1. Navigate to **"🔍 Process Payment"** page
2. Select **"📝 Enter Manually"**
3. Enter these EXACT values:

```
Payment ID:          TEST-SANCTIONS-001
Amount ($):          10000
Currency:            USD
Payment Type:        WIRE
Status:              PENDING
Counterparty:        BadCorp LLC     ← EXACT NAME! Case-sensitive
Country:             US
Source Account:      ACC001
Destination Account: ACC002
☑ New Counterparty   (checked)
☐ High Value         (unchecked)
```

4. Click **"🔍 Analyze for Anomalies"**

### Expected Result:

```
🚨 Risk Level: HIGH
🚨 Anomaly Score: 0.95+
⚠️ Sanctions: BLOCKED
🚨 Manual Review: YES
🚨 Detected Anomalies: "Sanctioned entity detected"
🚨 Reasoning: "Payment to sanctioned entity - compliance violation"
```

**Important:** The counterparty name must be **"BadCorp LLC"** exactly (check your Neo4j for the exact name in `SanctionedEntity` nodes).

---

## 📋 SCENARIO 4: Pattern Learning (Intelligent Automation)

**Goal:** Show how the system learns error resolution patterns

### Different Page!

1. Navigate to **"📚 Pattern Learning"** page (not Anomaly Detection!)
2. (Optional) Expand **"ℹ️ What this does"** to show explanation
3. Click **"🚀 Start Learning"**
4. Watch the **"🤖 Agent Activity"** panel:
   - "▶ Run started: abc123..."
   - "✓ Querying historical payments..."
   - "✓ Analyzing error-action patterns..."
   - "✓ Pattern discovery complete"
5. Wait 5-10 seconds for completion

### Expected Result:

```
📊 Patterns discovered: 14

Example patterns shown:
- ERR_LIMIT_EXCEEDED → APPROVE (25 cases, 100% success)
- ERR_FRAUD_ALERT → APPROVE (21 cases, 100% success)
- ERR_ACCOUNT_CLOSED → REJECT (18 cases, 100% success)
- ERR_ROUTING → REROUTE (17 cases, 100% success)
- ERR_FORMAT → REPAIR (16 cases, 100% success)
...
```

6. Expand **"📋 Discovered Patterns"** to show details
7. Click on any pattern to see:
   - Error code
   - Recommended action
   - Support count (how many cases)
   - Success rate
   - Example payment IDs

### Demo Narration:

> "The system just analyzed 245 historical payment failures and the manual fixes that resolved them. It discovered 14 intelligent patterns showing which actions work best for each error type. For example, routing errors are best fixed by rerouting through an intermediary bank - that's worked 17 times with 100% success. This is how the system learns to automate repetitive fixes."

---

## 📋 SCENARIO 5: System Overview (Operational Dashboard)

**Goal:** Show live operational metrics

### Home Page Dashboard

1. Navigate to **"🏠 Home"** page
2. Point out the **"📊 System Overview"** section:

```
API Status:       ● Online (green indicator)
Payments:         600 Total
Baselines:        138 Computed
Sanctioned:       3 Blocked
Patterns:         14 Learned
```

3. Open the **"📊 Activity"** tab:
   - Top Counterparties: Company-84 (9 payments), Company-70 (9 payments), etc.
   - Top Accounts: ACC-1044 ($636K volume), ACC-1001 ($587K volume), etc.

4. Open the **"📈 Coverage"** tab:
   - Counterparties: 100% coverage
   - Accounts: 100% coverage

### Demo Narration:

> "This is our operational command center. We're actively monitoring 600 payments across 138 counterparties with behavioral baselines. We've blocked 3 sanctioned entities from receiving any funds. The system has learned 14 automation patterns from historical data. 100% coverage means every single counterparty and account is under active anomaly detection."

---

## 🎬 Recommended Demo Flow (7 Minutes)

### **Act 1: Normal → Fraud (3 minutes)**

1. **Start:** "Let me show you a routine payment to one of our regular vendors"
2. **Load:** Company-30 payment from database ($5K)
3. **Analyze:** Click button, watch agent work
4. **Result:** LOW/MEDIUM risk ✅ "Auto-approved in under 2 seconds"
5. **Transition:** "Now watch what happens if I change the amount to $500,000"
6. **Modify:** Change amount to 500000, check High Value
7. **Analyze:** Click button again
8. **Result:** HIGH risk 🚨 "FRAUD DETECTED - flagged for review!"
9. **Explain:** "Same vendor, but 100× the normal amount - caught instantly before any money moved"

### **Act 2: Compliance (2 minutes)**

1. **Setup:** "The most critical feature is sanctions compliance"
2. **Enter:** Switch to manual entry, type "BadCorp LLC"
3. **Analyze:** Click button
4. **Result:** BLOCKED ⚠️ "Sanctioned entity - cannot process"
5. **Explain:** "Without this check, we'd face $50K-$10M fines per violation. Every payment is screened in real-time."

### **Act 3: Intelligence (2 minutes)**

1. **Navigate:** Go to Pattern Learning page
2. **Execute:** Click "Start Learning"
3. **Show:** Watch patterns appear (14 total)
4. **Explain:** "The system analyzed 245 historical failures and learned which actions fix which errors. This enables intelligent automation - not just detection, but resolution."
5. **Bonus:** Go to Home page, show System Overview metrics

---

## 🐛 Troubleshooting

### Issue: "Loading payments from database..." hangs

**Fix:** Neo4j port-forward not running. Run:
```bash
oc port-forward -n payments svc/payments-db 7474:7474 7687:7687
```

### Issue: Pattern Learning shows "0 patterns discovered"

**Fix:** Backend needs restart with fixed code. Already fixed in latest deployment.

### Issue: Risk score is different than expected

**Explanation:** Risk scores depend on actual baseline data in your Neo4j database. Company-30's baseline might differ from demo expectations. This is normal - explain that scores are data-driven.

### Issue: "BadCorp LLC" not found in sanctions

**Fix:** Check exact name in Neo4j:
```cypher
MATCH (s:SanctionedEntity) RETURN s.name
```
Use the exact name shown (case-sensitive).

---

## 📋 Printable Cheat Sheet

```
┌─────────────────────────────────────────────────────────────┐
│                   UI DEMO CHEAT SHEET                       │
├─────────────────────────────────────────────────────────────┤
│ SCENARIO 1: Normal Payment                                  │
│ • Load: Company-30 from database                            │
│ • Amount: $5,000 (keep as-is)                               │
│ • Result: LOW/MEDIUM risk ✅                                │
├─────────────────────────────────────────────────────────────┤
│ SCENARIO 2: Fraud Detection                                 │
│ • Same as above, but change:                                │
│ • Amount: $500,000 (type it)                                │
│ • Check: ☑ High Value                                       │
│ • Result: HIGH risk 🚨                                      │
├─────────────────────────────────────────────────────────────┤
│ SCENARIO 3: Sanctions                                       │
│ • Enter Manually                                            │
│ • Counterparty: BadCorp LLC                                 │
│ • Amount: $10,000                                           │
│ • Result: BLOCKED ⚠️                                        │
├─────────────────────────────────────────────────────────────┤
│ SCENARIO 4: Pattern Learning                                │
│ • Go to Pattern Learning page                               │
│ • Click "Start Learning"                                    │
│ • Result: 14 patterns discovered 🧠                         │
├─────────────────────────────────────────────────────────────┤
│ SCENARIO 5: System Overview                                 │
│ • Go to Home page                                           │
│ • Show: 600 payments, 138 baselines, 3 sanctioned 📊       │
└─────────────────────────────────────────────────────────────┘
```

---

## ✅ Pre-Demo Checklist

- [ ] Neo4j port-forward running (`oc port-forward -n payments svc/payments-db 7474:7474 7687:7687`)
- [ ] Backend API accessible (check Home page "API: ● Online")
- [ ] Company-30 payments exist in database (check "Load from Database" dropdown)
- [ ] BadCorp LLC exists in `SanctionedEntity` nodes (verify in Neo4j Browser)
- [ ] Pattern Learning returns 14 patterns (test it once before demo)
- [ ] UI loads without errors (no "Loading..." spinners stuck)

---

Good luck with your demo! 🎉

