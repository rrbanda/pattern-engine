# Neo4j Graph Schema for Pattern Engine

## Design Philosophy
Use Neo4j as a **graph database** to capture relationships and enable graph-based pattern discovery.

## Node Types

### 1. Payment
```cypher
(:Payment {
  payment_id: String,
  amount: Float,
  currency: String,
  source_account: String,
  destination_account: String,
  counterparty_name: String,
  status: String,
  timestamp: DateTime,
  business_day: String,
  hour_of_day: Integer,
  is_new_counterparty: Boolean,
  is_high_value: Boolean
})
```

### 2. ErrorType
```cypher
(:ErrorType {
  error_code: String,          // e.g., "ERR_ROUTING"
  description: String,
  category: String,            // e.g., "ROUTING", "VALIDATION", "COMPLIANCE"
  severity: String             // "LOW", "MEDIUM", "HIGH"
})
```

### 3. ManualAction
```cypher
(:ManualAction {
  action_id: String,
  action_type: String,         // REPAIR, REROUTE, RETRY, APPROVE, REJECT
  action_details: String,
  reason: String,
  outcome: String,             // SUCCESS, FAILED
  timestamp: DateTime,
  time_spent_minutes: Integer
})
```

### 4. Pattern
```cypher
(:Pattern {
  pattern_id: String,
  pattern_name: String,
  description: String,
  recommended_action: String,
  confidence_score: Float,
  support_count: Integer,
  success_rate: Float,
  created_at: DateTime,
  reasoning: String
})
```

### 5. Country
```cypher
(:Country {
  code: String,                // e.g., "US", "DE", "UK"
  name: String,
  region: String               // e.g., "Europe", "Asia", "Americas"
})
```

### 6. PaymentType
```cypher
(:PaymentType {
  code: String,                // e.g., "SWIFT", "WIRE", "ACH"
  name: String,
  description: String
})
```

### 7. Operator
```cypher
(:Operator {
  name: String,
  specializations: [String],   // Error types they handle well
  avg_resolution_time: Float
})
```

## Relationships

### Payment Flow Relationships
```cypher
(Payment)-[:HAS_ERROR]->(ErrorType)
(Payment)-[:RESOLVED_BY]->(ManualAction)
(Payment)-[:TO_COUNTRY]->(Country)
(Payment)-[:OF_TYPE]->(PaymentType)
```

### Error Resolution Patterns
```cypher
(ErrorType)-[:TYPICALLY_RESOLVED_WITH {
  success_rate: Float,
  count: Integer,
  avg_time_minutes: Float
}]->(ManualAction)
```

### Pattern Learning Relationships
```cypher
(Pattern)-[:LEARNED_FROM]->(Payment)
(Pattern)-[:MATCHES_ERROR]->(ErrorType)
(Pattern)-[:RECOMMENDS]->(ManualAction)
(Pattern)-[:APPLIES_TO_COUNTRY]->(Country)
(Pattern)-[:APPLIES_TO_TYPE]->(PaymentType)
```

### Operator Expertise
```cypher
(ManualAction)-[:PERFORMED_BY]->(Operator)
(Operator)-[:EXPERT_IN {
  success_rate: Float,
  cases_handled: Integer
}]->(ErrorType)
```

### Temporal Patterns
```cypher
(Payment)-[:OCCURRED_ON_DAY {day: String}]->(TimePattern)
(Payment)-[:OCCURRED_AT_HOUR {hour: Integer}]->(TimePattern)
```

## Graph Queries for Pattern Discovery

### 1. Find Similar Payment Failures
```cypher
// Find payments with similar characteristics
MATCH (p1:Payment)-[:HAS_ERROR]->(e:ErrorType),
      (p1)-[:TO_COUNTRY]->(c:Country),
      (p1)-[:OF_TYPE]->(pt:PaymentType)
MATCH (p2:Payment)-[:HAS_ERROR]->(e),
      (p2)-[:TO_COUNTRY]->(c),
      (p2)-[:OF_TYPE]->(pt)
WHERE p1 <> p2
RETURN p1, p2, e, c, pt
// Graph reveals clusters of similar failures
```

### 2. Discover Successful Resolution Patterns
```cypher
// Find error types with consistent resolutions
MATCH (e:ErrorType)-[r:TYPICALLY_RESOLVED_WITH]->(a:ManualAction)
WHERE r.success_rate > 0.8 AND r.count >= 3
RETURN e.error_code, a.action_type, r.success_rate, r.count
ORDER BY r.success_rate DESC, r.count DESC
```

### 3. Context-Aware Pattern Matching
```cypher
// Match payment to patterns with full context
MATCH (p:Payment)-[:HAS_ERROR]->(e:ErrorType),
      (p)-[:TO_COUNTRY]->(c:Country),
      (p)-[:OF_TYPE]->(pt:PaymentType)
MATCH (pattern:Pattern)-[:MATCHES_ERROR]->(e),
      (pattern)-[:APPLIES_TO_COUNTRY]->(c),
      (pattern)-[:APPLIES_TO_TYPE]->(pt)
RETURN pattern
ORDER BY pattern.confidence_score DESC
LIMIT 5
// Graph traversal provides context-aware matching
```

### 4. Find Expert Operators
```cypher
// Which operators are best at specific errors?
MATCH (op:Operator)-[exp:EXPERT_IN]->(e:ErrorType)
WHERE exp.success_rate > 0.85
RETURN op.name, e.error_code, exp.success_rate, exp.cases_handled
ORDER BY exp.success_rate DESC, exp.cases_handled DESC
```

### 5. Temporal Pattern Analysis
```cypher
// Find time-based patterns
MATCH (p:Payment)-[:HAS_ERROR]->(e:ErrorType)
WHERE p.business_day IN ['Monday', 'Friday']
  AND p.hour_of_day >= 16
RETURN e.error_code, count(p) as frequency, p.business_day, p.hour_of_day
ORDER BY frequency DESC
// Discover: "ERR_ROUTING failures spike on Friday afternoons"
```

## Benefits of Graph Approach

### 1. Pattern Discovery
- Graph algorithms (Louvain, PageRank) find hidden patterns
- Community detection reveals error clusters
- Centrality measures identify critical nodes

### 2. Context-Aware Matching
- Traversal includes full payment context
- Relationships capture nuanced patterns
- Graph distance measures similarity

### 3. Visual Exploration
- Can visualize patterns as subgraphs
- See relationships between errors, actions, patterns
- Interactive exploration in Neo4j Browser

### 4. Scalability
- Graph queries scale better than table joins
- Index on key properties (error_code, pattern_id)
- Optimized for traversals

### 5. Evolution Tracking
- Track how patterns change over time
- See which patterns become more/less reliable
- Prune outdated patterns automatically

## Example Use Cases

### Use Case 1: Discover Pattern
```cypher
// Agent wants to learn patterns
CALL {
  MATCH (p:Payment)-[:HAS_ERROR]->(e:ErrorType)
  MATCH (p)-[:RESOLVED_BY]->(a:ManualAction {outcome: 'SUCCESS'})
  WITH e, a, count(p) as support, 
       count(CASE WHEN a.outcome = 'SUCCESS' THEN 1 END) * 1.0 / count(p) as success_rate
  WHERE support >= 3 AND success_rate >= 0.7
  
  // Create pattern node
  CREATE (pattern:Pattern {
    pattern_id: 'PAT-' + id(pattern),
    pattern_name: e.error_code + ' → ' + a.action_type,
    confidence_score: success_rate,
    support_count: support,
    created_at: datetime()
  })
  
  // Link to error and action
  CREATE (pattern)-[:MATCHES_ERROR]->(e)
  CREATE (pattern)-[:RECOMMENDS]->(a)
  
  RETURN pattern
}
```

### Use Case 2: Match Payment to Pattern
```cypher
// Agent wants to find pattern for new payment
MATCH (p:Payment {payment_id: $payment_id})-[:HAS_ERROR]->(e:ErrorType)
MATCH (pattern:Pattern)-[:MATCHES_ERROR]->(e)
MATCH (pattern)-[:RECOMMENDS]->(a:ManualAction)
RETURN pattern, a
ORDER BY pattern.confidence_score DESC
LIMIT 1
```

### Use Case 3: Track Pattern Performance
```cypher
// See how well patterns perform over time
MATCH (pattern:Pattern)-[:LEARNED_FROM]->(p:Payment)
WHERE p.timestamp > datetime() - duration('P30D')
WITH pattern, count(p) as recent_usage
RETURN pattern.pattern_id, pattern.pattern_name, recent_usage
ORDER BY recent_usage DESC
```

---

## Implementation Priority

1. ✅ **Core Nodes**: Payment, ErrorType, ManualAction
2. ✅ **Core Relationships**: HAS_ERROR, RESOLVED_BY
3. ✅ **Enrichment Nodes**: Country, PaymentType, Operator
4. ✅ **Pattern Nodes**: Pattern with LEARNED_FROM relationships
5. ✅ **Temporal Nodes**: TimePattern (optional, for advanced analytics)

This schema enables true graph-based intelligence!

