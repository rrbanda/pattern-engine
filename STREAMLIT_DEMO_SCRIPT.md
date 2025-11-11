# Streamlit UI - Demo Script

**Total Time:** 5 minutes  
**Audience:** Technical or business stakeholders

---

## 🎯 Demo Flow Overview

```
1. Pattern Learning    →    2. Payment Processing    →    3. Results
   (Learn from past)        (Apply to new case)          (Automated or Manual)
```

---

## Part 1: Pattern Learning (2 min)

### What You're Showing:
"The system learns automation patterns by analyzing historical payment failures and how operators manually resolved them."

### Steps:
1. **Navigate to "Pattern Learning"** (left sidebar)
2. **Click "🚀 Start Learning"** button
3. **Watch the agent work:**
   - Shows real-time API calls
   - Agent queries Neo4j graph database
   - Discovers patterns from 200 historical payments
4. **Results appear:**
   - "10 patterns discovered"
   - Shows pattern cards with:
     - Pattern name (e.g., "Routing - REROUTE")
     - Confidence: 100%
     - Support: 5 cases
     - Success rate: 100%

### What to Say:
> "The agent just analyzed 200 historical payments from our graph database and discovered 10 automation patterns. For example, it learned that when we see error code ERR_ROUTING, we should REROUTE the payment - and this worked 100% of the time in 5 past cases."

**Key Point:** This happens ONCE - learns from all historical data.

---

## Part 2: Payment Processing (2 min)

### What You're Showing:
"Now we'll submit a NEW failed payment and watch the system automatically resolve it using the patterns it just learned."

### Steps:
1. **Navigate to "Payment Processing"** (left sidebar)
2. **Show the form** (pre-filled with example):
   ```
   Payment ID: PAY20251110...
   Amount: $1,000
   Error Code: ERR_ROUTING  ← This matches our learned pattern!
   Error Message: Invalid routing number
   ```
3. **Click "⚡ Process Payment"** button
4. **Watch the automation:**
   - Pattern Matcher finds: "Routing - REROUTE" (100% confidence)
   - Action Executor validates and executes
   - Status: SUCCESS 

### What to Say:
> "I submitted a payment that failed with error ERR_ROUTING. The system matched it to the pattern it learned earlier with 100% confidence, validated it was safe to automate (low risk, known counterparty), and automatically executed the REROUTE action in 2 seconds. Without automation, an operator would have taken 15 minutes to do this manually."

---

## Part 3: Show Safety (1 min - Optional)

### What You're Showing:
"The system is conservative - not everything gets automated."

### Steps:
1. **Change the payment to high-risk:**
   - Amount: $500,000 (over $100K threshold)
   - Check "High Value" box
   - Check "New Counterparty" box
2. **Process again**
3. **Watch it route to manual review:**
   - Pattern matched
   - But risk too high
   - Decision: MANUAL_REVIEW ⚠️

### What to Say:
> "Even though there's a matching pattern, the system detected this is a high-value payment to a new counterparty. It conservatively routes this to manual review for human oversight. That's why we have a 65% manual review rate - safety first."

---

## 🎨 Visual Demo Tips

### What to Point Out:
1. **Real-time streaming** - Activity log shows it's calling real agents
2. **Graph database** - Patterns come from Neo4j relationships
3. **Confidence scores** - System shows how certain it is
4. **Reasoning** - Each decision has explanation
5. **Configuration** - All thresholds from config.yaml (no hardcoding)

### Common Questions:

**Q: "Is this hardcoded?"**
A: "No - click Pattern Learning again and you'll see different timestamps. It's calling live agents that query Neo4j. Also, the config shows we pull thresholds from config.yaml."

**Q: "What if the pattern is wrong?"**
A: "Patterns need minimum 3 cases and 70% success rate to be learned. Plus, high-risk cases always go to manual review regardless of pattern confidence."

**Q: "How many patterns can it learn?"**
A: "Unlimited - depends on your historical data. In this demo we have 200 payments and discovered 10 patterns. In production with thousands of payments, you'd discover hundreds of patterns."

**Q: "Can we customize the thresholds?"**
A: "Yes - everything in config.yaml: minimum support, confidence thresholds, success rate requirements, risk rules, etc."

---

## 🚀 Quick Demo (30 seconds)

If you only have 30 seconds:

1. Show **Pattern Learning results** (already run)
   - "10 patterns learned from 200 historical payments"
2. Show **one Payment Processing**
   - "Matched pattern, 100% confidence, automated in 2 seconds"
3. Show **metrics**
   - "35% automation rate, 65% manual review (conservative)"

Done!

---

## 🎯 Key Messages

1. **Learns from history** - No manual rule creation
2. **Autonomous agents** - Not hardcoded logic
3. **Safety first** - Conservative approach
4. **Graph-based** - Rich context from relationships
5. **Configurable** - All thresholds in config.yaml

---

## 🐛 Troubleshooting

**Problem:** "Start Learning" does nothing
- **Fix:** Check agentic platform API is running (should see  in sidebar)

**Problem:** No patterns discovered
- **Fix:** Ensure Neo4j has data (200 Payment nodes expected)

**Problem:** Processing fails
- **Fix:** Run Pattern Learning first (need patterns to match against)

---

**End of Demo Script**

