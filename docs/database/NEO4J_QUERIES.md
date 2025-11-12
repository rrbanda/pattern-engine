# Neo4j Visualization Queries - Demo Aligned

These queries align with the demo scenarios in `demo.md` and `DEMO_CURL.md`.

---

## 📊 SCENARIO 1: Normal Payment Baseline (Company-30)

**Purpose:** Shows how baselines are stored for anomaly detection

**Visualization Query:**
```cypher
MATCH path = (p:Payment)-[:TO_COUNTERPARTY]->(cp:Counterparty {name: 'Company-30'})-[:HAS_BASELINE]->(b:Baseline)
RETURN path LIMIT 5
```

**What you'll see:**
- Payment nodes connected to Company-30
- The Counterparty node
- The Baseline node with `avg_amount`, `std_dev`, `payment_count`

**Data Query:**
```cypher
MATCH (cp:Counterparty {name: 'Company-30'})-[:HAS_BASELINE]->(b:Baseline)
RETURN cp.name AS Counterparty, 
       b.avg_amount AS AvgAmount, 
       b.std_dev_amount AS StdDev,
       b.payment_count AS TotalPayments,
       b.min_amount AS MinAmount,
       b.max_amount AS MaxAmount
```

---

## 🚨 SCENARIO 2: Large Amount Detection (Statistical Anomaly)

**Purpose:** Shows baseline statistics for detecting $500K fraud attempt

**Baseline Analysis Query:**
```cypher
MATCH (cp:Counterparty {name: 'Company-30'})-[:HAS_BASELINE]->(b:Baseline)
RETURN cp.name AS Counterparty, 
       b.avg_amount AS AvgAmount, 
       b.std_dev_amount AS StdDev,
       b.payment_count AS TotalPayments,
       b.avg_amount + (3 * b.std_dev_amount) AS ThreeStdDevsAbove,
       500000 AS TestAmount,
       (500000 - b.avg_amount) / b.std_dev_amount AS ZScore
```

**What you'll see:**
- How far $500K deviates from the baseline (Z-score)
- Average amount vs. test amount
- Statistical thresholds

---

## ⚠️ SCENARIO 3: Sanctions Screening (Compliance)

**Purpose:** Shows sanctioned entities that get blocked

**Visualization Query:**
```cypher
MATCH (s:SanctionedEntity)
RETURN s LIMIT 10
```

**Data Query:**
```cypher
MATCH (s:SanctionedEntity)
RETURN s.name AS Entity, 
       s.type AS Type, 
       s.reason AS Reason,
       s.list_name AS SanctionsList
ORDER BY s.name
```

**What you'll see:**
- "BadCorp LLC" and other sanctioned entities
- Entity types (individual, organization)
- Sanctions reasons (terrorism, corruption, etc.)

---

## 🧠 SCENARIO 4: Pattern Learning (Error Resolution Patterns)

**Purpose:** Shows the 14 learned patterns for auto-remediation

**BEST VISUALIZATION - Complete Pattern Graph:**
```cypher
MATCH path = (e:ErrorType)-[r:TYPICALLY_RESOLVED_WITH]->(at:ActionType)
RETURN path
```

**What you'll see:**
- All 14 error types as nodes
- Action types as nodes
- Relationships showing which action fixes which error
- Relationship properties: count, success_rate, avg_time

**Data Query with Details:**
```cypher
MATCH (e:ErrorType)-[r:TYPICALLY_RESOLVED_WITH]->(at:ActionType)
RETURN e.error_code AS Error,
       e.description AS ErrorDescription,
       at AS RecommendedAction,
       r.count AS SuccessfulCases,
       r.success_rate AS SuccessRate,
       r.avg_time AS AvgResolutionTime
ORDER BY r.count DESC
```

**See How Patterns Are Learned:**
```cypher
MATCH path = (p:Payment)-[:HAS_ERROR]->(e:ErrorType),
             (p)-[:RESOLVED_BY]->(a:ManualAction)-[:PERFORMED_BY]->(o:Operator)
WHERE e.error_code = 'ERR_ROUTING'
RETURN path LIMIT 5
```

**What you'll see:**
- Historical payments with errors
- Manual actions that fixed them
- Operators who performed the fixes
- This is what Pattern Learner analyzes!

---

## 📈 SCENARIO 5: System Overview (Complete Graph)

**Purpose:** Shows the entire payment ecosystem

**Complete Pattern Discovery Pipeline:**
```cypher
MATCH path = (p:Payment)-[:HAS_ERROR]->(e:ErrorType)-[:TYPICALLY_RESOLVED_WITH]->(at:ActionType)
RETURN path LIMIT 10
```

**Payment Ecosystem with Country & Baseline:**
```cypher
MATCH path = (p:Payment)-[:TO_COUNTERPARTY]->(cp:Counterparty)-[:IN_COUNTRY]->(c:Country)
WHERE cp.name = 'Company-30'
OPTIONAL MATCH baseline = (cp)-[:HAS_BASELINE]->(b:Baseline)
RETURN path, baseline LIMIT 5
```

**System Stats:**
```cypher
MATCH (n)
RETURN DISTINCT labels(n)[0] AS NodeType, count(*) AS Count
ORDER BY Count DESC
```

---

## 🎨 BONUS QUERIES FOR DEMO

### Top Counterparties (for "System Overview" dashboard)
```cypher
MATCH (cp:Counterparty)<-[:TO_COUNTERPARTY]-(p:Payment)
WITH cp, count(p) AS payment_count
RETURN cp.name AS Counterparty, payment_count
ORDER BY payment_count DESC
LIMIT 10
```

### Top Accounts by Volume (for "System Overview" dashboard)
```cypher
MATCH (p:Payment)
WITH p.source_account AS account, sum(p.amount) AS total_volume, count(*) AS payment_count
RETURN account, total_volume, payment_count
ORDER BY total_volume DESC
LIMIT 10
```

### Error Distribution (shows which errors are most common)
```cypher
MATCH (p:Payment)-[:HAS_ERROR]->(e:ErrorType)
RETURN e.error_code AS ErrorType, 
       e.description AS Description,
       count(p) AS Occurrences
ORDER BY Occurrences DESC
```

### Operator Expertise (shows which operators handle which errors best)
```cypher
MATCH (o:Operator)-[r:EXPERT_IN]->(e:ErrorType)
RETURN o.name AS Operator,
       e.error_code AS ErrorExpertise,
       r.cases_handled AS CasesHandled,
       r.success_rate AS SuccessRate
ORDER BY r.success_rate DESC, r.cases_handled DESC
LIMIT 10
```

---

## 🔍 QUICK DEMO VERIFICATION QUERIES

### 1. Check if Company-30 baseline exists
```cypher
MATCH (cp:Counterparty {name: 'Company-30'})-[:HAS_BASELINE]->(b:Baseline)
RETURN b
```

### 2. Check if BadCorp LLC is sanctioned
```cypher
MATCH (s:SanctionedEntity)
WHERE s.name CONTAINS 'BadCorp' OR s.name CONTAINS 'Suspicious'
RETURN s
```

### 3. Check pattern count (should be 14)
```cypher
MATCH (e:ErrorType)-[:TYPICALLY_RESOLVED_WITH]->(at:ActionType)
RETURN count(*) AS PatternCount
```

### 4. Database summary (for "System Overview")
```cypher
CALL {
  MATCH (p:Payment) RETURN count(p) AS payments
  UNION ALL
  MATCH (b:Baseline) RETURN count(b) AS baselines
  UNION ALL
  MATCH (s:SanctionedEntity) RETURN count(s) AS sanctioned
  UNION ALL
  MATCH ()-[r:TYPICALLY_RESOLVED_WITH]->() RETURN count(r) AS patterns
}
RETURN *
```

---

## 💡 Neo4j Browser Tips

1. **Switch Views:** Click "Table" → "Graph" button to toggle
2. **Expand Nodes:** Double-click any node to see its relationships
3. **Filter Results:** Use the slider to limit displayed nodes
4. **Save Queries:** Click the star icon to bookmark
5. **Export Data:** Click download icon for CSV/JSON export

---

## 🎯 Best Queries for Each Demo Scenario

| Demo Step | Best Neo4j Query |
|-----------|------------------|
| Scenario 1: Normal Payment | `MATCH (cp:Counterparty {name: 'Company-30'})-[:HAS_BASELINE]->(b:Baseline) RETURN b` |
| Scenario 2: Large Amount | `MATCH (cp:Counterparty {name: 'Company-30'})-[:HAS_BASELINE]->(b) RETURN b.avg_amount, b.std_dev_amount` |
| Scenario 3: Sanctions | `MATCH (s:SanctionedEntity) RETURN s` |
| Scenario 4: Pattern Learning | `MATCH path = (e:ErrorType)-[r:TYPICALLY_RESOLVED_WITH]->(at:ActionType) RETURN path` |
| Scenario 5: System Overview | `MATCH (n) RETURN DISTINCT labels(n)[0], count(*)` |

