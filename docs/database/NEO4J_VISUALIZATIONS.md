# Neo4j Stunning Visualizations for Demo

These queries create rich, interconnected graph visualizations similar to the impressive screenshot.

---

## 🎯 **RECOMMENDED: Complete Pattern Discovery System**

**Best for Demo - Shows the full AI learning pipeline:**

```cypher
MATCH path = (p:Payment)-[:HAS_ERROR]->(e:ErrorType)-[:TYPICALLY_RESOLVED_WITH]->(at:ActionType),
      resolution = (p)-[:RESOLVED_BY]->(ma:ManualAction)-[:PERFORMED_BY]->(o:Operator),
      expertise = (o)-[:EXPERT_IN]->(e)
RETURN path, resolution, expertise
LIMIT 100
```

**With Counterparties (even more connections):**

```cypher
MATCH path = (p:Payment)-[:HAS_ERROR]->(e:ErrorType)-[:TYPICALLY_RESOLVED_WITH]->(at:ActionType),
      resolution = (p)-[:RESOLVED_BY]->(ma:ManualAction)-[:PERFORMED_BY]->(o:Operator),
      expertise = (o)-[:EXPERT_IN]->(e),
      counterparty = (p)-[:TO_COUNTERPARTY]->(cp:Counterparty)
RETURN path, resolution, expertise, counterparty
LIMIT 100
```

**What you'll see:**
- 🔵 Payment nodes (cyan)
- 🔴 ErrorType nodes (pink)
- 🟡 ActionType nodes (yellow/orange)
- 🟢 ManualAction nodes (green)
- 🟣 Operator nodes (purple)
- 🟠 Counterparty nodes (orange)
- Multiple relationship types creating a dense, interconnected web

**Relationships shown:**
- `HAS_ERROR` - Payments → Errors
- `TYPICALLY_RESOLVED_WITH` - Errors → Actions (the 14 learned patterns!)
- `RESOLVED_BY` - Payments → Manual Actions
- `PERFORMED_BY` - Actions → Operators
- `EXPERT_IN` - Operators → Error Types
- `TO_COUNTERPARTY` - Payments → Counterparties

---

## ✨ **Alternative 1: Maximum Density Graph**

**Shows ALL node types and relationships:**

```cypher
MATCH (n)
WHERE labels(n)[0] IN ['Payment', 'ErrorType', 'ActionType', 'ManualAction', 
                       'Operator', 'Counterparty', 'Country', 'Baseline', 
                       'SourceAccount', 'PaymentType']
WITH collect(n) as nodes
MATCH (n1)-[r]->(n2)
WHERE labels(n1)[0] IN ['Payment', 'ErrorType', 'ActionType', 'ManualAction', 
                        'Operator', 'Counterparty', 'Country', 'Baseline']
  AND labels(n2)[0] IN ['Payment', 'ErrorType', 'ActionType', 'ManualAction', 
                        'Operator', 'Counterparty', 'Country', 'Baseline']
RETURN n1, r, n2
LIMIT 300
```

**Creates a super dense graph with 100+ nodes and 150+ relationships!**

---

## ✨ **Alternative 2: Multi-Layer Payment Ecosystem**

**Shows payments flowing through multiple systems:**

```cypher
MATCH path = (p:Payment)-[:TO_COUNTERPARTY]->(cp:Counterparty),
      baseline = (cp)-[:HAS_BASELINE]->(b:Baseline),
      country = (cp)-[:IN_COUNTRY]->(c:Country),
      error = (p)-[:HAS_ERROR]->(e:ErrorType),
      pattern = (e)-[:TYPICALLY_RESOLVED_WITH]->(at:ActionType)
RETURN path, baseline, country, error, pattern
LIMIT 150
```

**Shows:**
- Payment routing (Payments → Counterparties → Countries)
- Baseline analytics (Counterparties → Baselines)
- Error patterns (Errors → Actions)
- Resolution process (Payments → Actions → Operators)
- Expertise mapping (Operators → Errors)

---

## ✨ **Alternative 3: Focused Pattern Learning View**

**Simplified but still impressive - focuses on core pattern discovery:**

```cypher
MATCH path = (p:Payment)-[:HAS_ERROR]->(e:ErrorType),
      pattern = (e)-[:TYPICALLY_RESOLVED_WITH]->(at:ActionType),
      resolution = (p)-[:RESOLVED_BY]->(ma:ManualAction)-[:PERFORMED_BY]->(o:Operator),
      expertise = (o)-[:EXPERT_IN]->(e)
RETURN path, pattern, resolution, expertise
LIMIT 75
```

**Perfect for explaining how the system learns patterns from historical data!**

---

## ✨ **Alternative 4: Complete Error Resolution Pipeline**

**Shows the full journey from error to solution:**

```cypher
MATCH path = (p:Payment)-[:HAS_ERROR]->(e:ErrorType)-[:TYPICALLY_RESOLVED_WITH]->(at:ActionType)
WHERE e.error_code IN ['ERR_ROUTING', 'ERR_FRAUD_ALERT', 'ERR_LIMIT_EXCEEDED', 'ERR_TIMEOUT', 'ERR_ACCOUNT_CLOSED']
OPTIONAL MATCH resolution = (p)-[:RESOLVED_BY]->(ma:ManualAction)-[:PERFORMED_BY]->(o:Operator)
OPTIONAL MATCH expertise = (o)-[:EXPERT_IN]->(e)
RETURN path, resolution, expertise
LIMIT 150
```

---

## 🎨 **Customization Tips**

### Increase Node Limit (for denser graphs):
1. Click **Settings** (gear icon) in Neo4j Browser
2. Find "Max neighbors" → set to **300**
3. Find "Max rows" → set to **300**
4. Click "Apply"

### Color Customization:
1. Run query to display graph
2. Click on any node type in the legend (right panel)
3. Choose custom colors:
   - **ErrorType** → Red/Pink
   - **ActionType** → Yellow/Orange
   - **Payment** → Cyan/Blue
   - **Operator** → Purple
   - **ManualAction** → Green

### Layout Options:
- **Force-directed** (default) - Best for showing clusters
- **Hierarchical** - Good for showing flow
- Click nodes and drag to manually adjust

---

## 🎯 **Demo Scenario: Pattern Learning Visualization**

**For SCENARIO 4 (Pattern Learning) in your demo, use this:**

```cypher
MATCH path = (p:Payment)-[:HAS_ERROR]->(e:ErrorType)-[:TYPICALLY_RESOLVED_WITH]->(at:ActionType),
      resolution = (p)-[:RESOLVED_BY]->(ma:ManualAction)-[:PERFORMED_BY]->(o:Operator)
WHERE e.error_code IN ['ERR_ROUTING', 'ERR_FRAUD_ALERT', 'ERR_LIMIT_EXCEEDED', 
                       'ERR_ACCOUNT_CLOSED', 'ERR_TIMEOUT']
RETURN path, resolution
LIMIT 100
```

**Narration:**
> "This graph shows how our AI learns patterns. See the pink nodes? Those are error types. The yellow nodes are recommended actions. The system analyzed hundreds of historical payments (blue nodes) and the manual fixes (green nodes) performed by operators (purple nodes), then discovered which actions work best for each error type. That's the TYPICALLY_RESOLVED_WITH relationship - our learned intelligence!"

---

## 📊 **Stats Query (to accompany visualization):**

```cypher
CALL {
  MATCH (p:Payment) RETURN 'Payments' as type, count(p) as count
  UNION ALL
  MATCH (e:ErrorType) RETURN 'Error Types' as type, count(e) as count
  UNION ALL
  MATCH (at:ActionType) RETURN 'Action Types' as type, count(at) as count
  UNION ALL
  MATCH ()-[r:TYPICALLY_RESOLVED_WITH]->() RETURN 'Learned Patterns' as type, count(r) as count
  UNION ALL
  MATCH (o:Operator) RETURN 'Expert Operators' as type, count(o) as count
  UNION ALL
  MATCH (cp:Counterparty) RETURN 'Counterparties' as type, count(cp) as count
  UNION ALL
  MATCH (b:Baseline) RETURN 'Baselines' as type, count(b) as count
}
RETURN type, count
ORDER BY count DESC
```

---

## 💡 **Pro Tips**

1. **Start with smaller LIMIT (50)** to see structure, then increase to 200+ for density
2. **Click and drag nodes** to organize the layout during demo
3. **Double-click any node** to expand its immediate connections
4. **Use Ctrl+Click** (or Cmd+Click on Mac) to select multiple nodes
5. **Right-click empty space** → "Run query again" to reset layout

---

## 🎬 **Demo Flow with Visualizations**

1. **Start:** Show full ecosystem with recommended query
2. **Scenario 1:** Click on a Counterparty node → shows its Baseline
3. **Scenario 3:** Click on a SanctionedEntity node
4. **Scenario 4:** Run pattern learning query, explain the error→action relationships
5. **Scenario 5:** Show stats query alongside the graph

This creates a compelling visual story of how the AI works!

