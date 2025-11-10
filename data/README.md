# Data Directory - Pure Neo4j Mode

## ⚠️ Important: This Folder is for Temporary Files Only

In **Pure Neo4j mode**, this folder is NOT used for runtime data. All payment data, patterns, and results are stored directly in the Neo4j graph database.

## 📁 Purpose

This directory exists **only** for initial data loading into Neo4j:

1. **Generate CSV files** (temporary):
   ```bash
   python scripts/generate_test_data.py --historical 200
   ```
   Creates:
   - `historical_payments.csv` (temporary)
   - `manual_actions.csv` (temporary)
   - `new_payments.csv` (temporary)

2. **Load into Neo4j**:
   ```bash
   python scripts/load_data_to_neo4j.py
   ```
   Reads CSVs → Creates Neo4j nodes/relationships → CSVs no longer needed

3. **Delete CSV files** (optional):
   ```bash
   rm data/*.csv
   ```
   The application doesn't need them after Neo4j is populated.

---

## 🔷 Runtime Data Location: Neo4j Graph Database

**All runtime data is in Neo4j:**
- Payments: `(:Payment)` nodes (200)
- Manual Actions: `(:ManualAction)` nodes (74)
- Patterns: `(:Pattern)` nodes (10)
- Errors: `(:ErrorType)` nodes (14)
- Countries: `(:Country)` nodes (15)
- Payment Types: `(:PaymentType)` nodes (7)
- Operators: `(:Operator)` nodes (8)

**Relationships:**
- `(Pattern)-[:LEARNED_FROM]->(Payment)` - Pattern lineage
- `(Pattern)-[:MATCHES_ERROR]->(ErrorType)` - Pattern targets
- `(Payment)-[:RESOLVED_BY]->(ManualAction)` - Resolutions
- And 200+ more graph relationships

---

## 🚫 What's NOT Here

- ❌ No `learned_patterns.json` (patterns stored in Neo4j)
- ❌ No runtime CSV files (data queried from Neo4j)
- ❌ No cached data (Neo4j is single source of truth)

---

## 🧹 Cleaning Up

CSV files in this directory are ignored by git (`.gitignore`) and can be safely deleted after loading into Neo4j. The application will continue to work as long as Neo4j contains the data.

To verify data is in Neo4j:
```bash
# Set Neo4j connection
export NEO4J_URI="bolt://localhost:7687"
export NEO4J_USERNAME="neo4j"
export NEO4J_PASSWORD="your-password"

# Test pattern learning (queries Neo4j, saves to Neo4j)
python main.py learn
```

