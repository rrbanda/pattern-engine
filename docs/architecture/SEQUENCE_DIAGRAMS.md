# Sequence Diagrams

Accurate sequence diagrams for the Pattern Engine workflows based on actual code implementation.

---

## 1. Anomaly Detection Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant API as LangGraph API
    participant WF as Workflow
    participant AD as Anomaly Detector Agent
    participant LLM as LLM (llama-4)
    participant Neo4j as Neo4j Database
    User->>UI: Click Analyze for Anomalies
    UI->>UI: Create payment data
    Note over UI: payment_id amount counterparty
    UI->>API: POST /runs/stream
    Note over UI,API: mode process new_payments
    API->>WF: Start workflow
    WF->>WF: Check mode and anomaly_enabled
    Note over WF: mode equals process AND anomaly_enabled true
    WF->>AD: Route to anomaly_detector_node
    AD->>LLM: Initialize ReAct Agent
    Note over AD,LLM: Agent with 4 tools
    LLM->>AD: Use check_sanctions_tool
    AD->>Neo4j: Query SanctionedEntity
    Note over AD,Neo4j: MATCH SanctionedEntity by name
    Neo4j-->>AD: No match found
    AD-->>LLM: Sanctions Clear
    LLM->>AD: Use get_counterparty_baseline_tool
    AD->>Neo4j: Query Counterparty Baseline
    Note over AD,Neo4j: MATCH Counterparty HAS_BASELINE Baseline
    Neo4j-->>AD: avg 33K std_dev 15K count 3
    AD-->>LLM: Baseline data retrieved
    LLM->>AD: Use compute_anomaly_score_tool
    AD->>AD: Calculate Z-score
    Note over AD: Z equals amount minus avg divided by std_dev
    AD->>AD: Identify anomalies
    Note over AD: Amount deviation detected
    AD-->>LLM: Anomaly score 0.70
    LLM->>AD: Use assess_risk_level_tool
    AD->>AD: Evaluate risk factors
    Note over AD: score greater than 0.7 means HIGH risk
    AD-->>LLM: Risk HIGH Manual Review YES
    LLM->>AD: Generate reasoning
    Note over LLM,AD: High anomaly score High-value transaction
    AD->>WF: Return anomaly results
    Note over AD,WF: risk_level HIGH score 0.70
    WF->>WF: Check risk level
    Note over WF: HIGH risk route to END
    WF->>API: Stream final state
    API->>UI: SSE stream events
    Note over API,UI: event values data
    UI->>UI: Update session state
    UI->>UI: Show results modal
    UI->>User: Display results
    Note over UI,User: Modal HIGH risk 50K Score 0.70
```

---

## 2. Pattern Learning Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant API as LangGraph API
    participant WF as Workflow
    participant PL as Pattern Learner Agent
    participant LLM as LLM (llama-4)
    participant Neo4j as Neo4j Database
    User->>UI: Click Start Learning
    UI->>API: POST /runs/stream
    Note over UI,API: mode learn pattern_learning_enabled true
    API->>WF: Start workflow
    WF->>WF: Check mode
    Note over WF: mode equals learn
    WF->>PL: Route to pattern_learner_node
    PL->>LLM: Initialize ReAct Agent
    Note over PL,LLM: Agent with 1 tool
    LLM->>PL: Use discover_error_resolution_patterns_tool
    PL->>Neo4j: Query error-action patterns
    Note over PL,Neo4j: Analyzing 245 failed payments
    Neo4j-->>PL: Pattern data
    Note over Neo4j,PL: error ROUTING action REROUTE count 17
    PL->>PL: Process results
    Note over PL: Found 14 patterns
    PL->>PL: Transform to pattern format
    loop For each discovered pattern
        PL->>PL: Create pattern object
        Note over PL: pattern_id name conditions action confidence
    end
    PL->>LLM: Patterns discovered
    Note over PL,LLM: 14 error-action patterns with scores
    LLM->>PL: Generate summary
    Note over LLM,PL: Discovered 14 patterns from historical data
    PL->>Neo4j: Store patterns optional
    Note over PL,Neo4j: CREATE Pattern if persistence enabled
    Neo4j-->>PL: Patterns stored
    PL->>WF: Return learned patterns
    Note over PL,WF: patterns_found 14 learned_patterns list
    WF->>WF: Update state
    Note over WF: learned_patterns equals results
    WF->>API: Stream final state
    API->>UI: SSE stream events
    Note over API,UI: event values data patterns_discovered 14
    UI->>UI: Parse results
    UI->>UI: Display patterns
    loop For each pattern
        UI->>User: Show pattern card
        Note over UI,User: ERR_ROUTING to REROUTE 17 cases 100%
    end
```

---

## 3. Combined Workflow (Full System)

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant API as LangGraph API
    participant WF as Workflow Router
    participant AD as Anomaly Detector
    participant PL as Pattern Learner
    participant PM as Pattern Matcher
    participant Neo4j as Neo4j Database
    Note over User,Neo4j: System Overview All Workflows
    Note over User,Neo4j: Path 1 Anomaly Detection Process Mode
    User->>UI: Analyze Payment
    UI->>API: mode process anomaly_enabled true
    API->>WF: Route decision
    WF->>AD: Anomaly detection
    AD->>Neo4j: Check sanctions baselines
    Neo4j-->>AD: Data
    AD->>WF: Risk assessment
    alt HIGH Risk
        WF->>API: Block payment
        API->>UI: HIGH risk result
    else LOW Risk
        WF->>API: Approve payment
        API->>UI: LOW risk result
    end
    Note over User,Neo4j: Path 2 Pattern Learning Learn Mode
    User->>UI: Start Learning
    UI->>API: mode learn
    API->>WF: Route to learner
    WF->>PL: Discover patterns
    PL->>Neo4j: Query error-action history
    Neo4j-->>PL: 245 failed payments
    PL->>PL: Analyze patterns
    PL->>WF: 14 patterns discovered
    WF->>API: Learning complete
    API->>UI: Show patterns
    Note over User,Neo4j: Path 3 Pattern Matching Future Auto-remediation
    Note over WF,PM: If payment has error and LOW risk
    WF->>PM: Match to known patterns
    PM->>Neo4j: Query learned patterns
    Neo4j-->>PM: Matching patterns
    PM->>PM: Select best action
    PM->>WF: Recommended fix
```

---

## 4. Data Flow Diagram

```mermaid
flowchart TD
    Start([User Action]) --> CheckMode{Mode?}
    
    %% Anomaly Detection Path
    CheckMode -->|process| AnomalyFlow[Anomaly Detection]
    AnomalyFlow --> CheckSanctions[1. Check Sanctions]
    CheckSanctions --> GetBaseline[2. Get Baseline]
    GetBaseline --> CalcScore[3. Calculate Anomaly Score]
    CalcScore --> AssessRisk[4. Assess Risk Level]
    AssessRisk --> RiskDecision{Risk Level?}
    RiskDecision -->|HIGH| BlockPayment[Block & Alert]
    RiskDecision -->|LOW/MEDIUM| ApprovePayment[Approve/Review]
    
    %% Pattern Learning Path
    CheckMode -->|learn| PatternFlow[Pattern Learning]
    PatternFlow --> QueryErrors[Query Failed Payments]
    QueryErrors --> QueryActions[Query Manual Actions]
    QueryActions --> GroupPatterns[Group by Error-Action]
    GroupPatterns --> FilterSupport[Filter by Support Count]
    FilterSupport --> CreatePatterns[Create Pattern Objects]
    CreatePatterns --> ReturnPatterns[Return 14 Patterns]
    
    %% Database
    CheckSanctions -.->|Query| Neo4j[(Neo4j)]
    GetBaseline -.->|Query| Neo4j
    QueryErrors -.->|Query| Neo4j
    QueryActions -.->|Query| Neo4j
    
    %% End
    BlockPayment --> End([Return to UI])
    ApprovePayment --> End
    ReturnPatterns --> End
    
    style AnomalyFlow fill:#ffcccc
    style PatternFlow fill:#ccffcc
    style Neo4j fill:#ccccff
```

---

## Key Components

### Anomaly Detection Tools
1. **check_sanctions_tool** - Query Neo4j for sanctioned entities
2. **get_counterparty_baseline_tool** - Retrieve historical payment patterns
3. **compute_anomaly_score_tool** - Calculate Z-score and detect anomalies
4. **assess_risk_level_tool** - Determine risk level and routing decision

### Pattern Learning Tools
1. **discover_error_resolution_patterns_tool** - Analyze historical error-action pairs

### Workflow Routing Logic
```python
if mode == "learn":
    → pattern_learner_node
elif mode == "process" and anomaly_detection_enabled:
    → anomaly_detector_node
    → if HIGH risk: END
    → if LOW risk: pattern_matcher_node (future)
```

---

## Timing Breakdown

### Anomaly Detection (~1.5 seconds)
- Sanctions check: 200ms
- Baseline retrieval: 300ms
- Anomaly calculation: 100ms
- Risk assessment: 200ms
- LLM reasoning: 500ms
- Response streaming: 200ms

### Pattern Learning (~8 seconds)
- Query failed payments: 2s
- Group and aggregate: 3s
- Create pattern objects: 1s
- LLM summary: 1s
- Response streaming: 1s

---

## Database Schema (Simplified)

```mermaid
erDiagram
    Payment ||--o{ Counterparty : TO_COUNTERPARTY
    Payment ||--o| ErrorType : HAS_ERROR
    Payment ||--o| ManualAction : RESOLVED_BY
    Counterparty ||--o| Baseline : HAS_BASELINE
    ErrorType ||--o{ ActionType : TYPICALLY_RESOLVED_WITH
    ManualAction }o--|| Operator : PERFORMED_BY
    
    Payment {
        string payment_id
        float amount
        string status
        string currency
    }
    
    Counterparty {
        string name
        string country
    }
    
    Baseline {
        float avg_amount
        float std_dev_amount
        int payment_count
    }
    
    ErrorType {
        string error_code
        string description
    }
    
    SanctionedEntity {
        string name
        string type
        string reason
    }
```

---

## Notes

- **ReAct Agent Pattern**: Agent reasons about which tools to use and in what order
- **Streaming**: Results stream back to UI in real-time via Server-Sent Events (SSE)
- **Graph Database**: Neo4j stores relationships enabling pattern discovery
- **Stateless**: Each request is independent, state managed by LangGraph
- **Tools**: Agents use function-calling to interact with Neo4j and perform calculations

