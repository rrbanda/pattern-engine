"""About page with system information and documentation."""

import streamlit as st
from ..config import get_config


def render():
    """Render the About page."""
    
    st.title("ℹ️ About This System")
    
    # Use Case
    st.header("🎯 Use Case")
    st.write("""
    **AI-Powered Anomaly Engine** for monitoring outgoing payments and automatically flagging 
    transactions that deviate from normal patterns.
    
    The system analyzes historical payment behavior including:
    - 💰 Transaction sizes and amounts
    - 📊 Payment frequencies and volumes
    - 🌍 Destinations and counterparties
    - 💱 Currencies and types
    - ⏰ Timing and business hours
    
    **Detects:** Operational errors, fraud attempts, and system misconfigurations **BEFORE** 
    they cause financial loss or compliance violations.
    """)
    
    st.divider()
    
    # How It Works
    st.header("⚙️ How It Works")
    
    tab1, tab2 = st.tabs(["🔍 Anomaly Detection (Primary)", "⚡ Failure Remediation (Extension)"])
    
    with tab1:
        st.subheader("Step 1: Baseline Learning")
        st.write("""
        The system builds behavioral baselines from historical payment data:
        - **Counterparty profiles**: Average amounts, typical hours, countries
        - **Account profiles**: Payment volumes, frequency patterns
        - **Statistical models**: Mean, standard deviation, Z-scores
        """)
        
        st.subheader("Step 2: Real-Time Analysis")
        st.write("""
        When a new payment arrives:
        1. **Sanctions Check**: Validate against blocked entities (CRITICAL)
        2. **Baseline Retrieval**: Get counterparty & account history from Neo4j
        3. **Anomaly Scoring**: Compute Z-scores for amount, timing, geography
        4. **Risk Assessment**: Classify as LOW/MEDIUM/HIGH risk
        """)
        
        st.subheader("Step 3: Intelligent Routing")
        st.write("""
        - **HIGH RISK** → Flagged for manual review (fraud prevention)
        - **LOW RISK** → Continue processing (normal flow)
        - **MEDIUM RISK** → Context-dependent (new counterparty, high value, etc.)
        """)
        
        st.code("""
Example: Statistical Anomaly
Payment: $150K to "Company-30" (typical: $5K ± $2K)
Z-Score: 48.3σ (EXTREME outlier)
Action: FLAGGED for manual review
Result: Fraud attempt caught before processing
        """, language="text")
    
    with tab2:
        st.write("""
        When payments pass anomaly checks but still fail due to technical errors, 
        the system can learn and auto-fix common issues:
        
        - 🔍 **Learn**: Analyze historical error → action patterns
        - 🎯 **Match**: Match new failures to learned patterns
        - ⚡ **Execute**: Auto-fix known issues (routing, formatting, etc.)
        
        **Example**: ERR_ROUTING → Automatically reroute via alternate correspondent bank
        """)
    
    st.divider()
    
    # Architecture
    st.header("🏗️ System Architecture")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Agentic Components")
        st.write("""
        **Autonomous ReAct Agents:**
        - 🔍 **Anomaly Detector**: Analyzes ALL incoming payments
        - 🧠 **Pattern Learner**: Discovers failure remediation patterns
        - 🎯 **Pattern Matcher**: Matches failures to known solutions
        - ⚡ **Action Executor**: Safely executes validated fixes
        """)
    
    with col2:
        st.subheader("Data & Storage")
        st.write("""
        **Neo4j Graph Database:**
        - Historical payment data
        - Behavioral baselines
        - Counterparty & account profiles
        - Sanctioned entity lists
        - Pattern relationships
        """)
    
    st.divider()
    
    # Key Features
    st.header("✨ Key Features")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**🎯 Proactive Detection**")
        st.caption("Catch fraud BEFORE processing")
        st.write("**📊 Statistical Models**")
        st.caption("Z-scores, outlier detection")
        st.write("**🚨 Compliance Checks**")
        st.caption("Sanctioned entity blocking")
    
    with col2:
        st.write("**🧠 Behavioral Learning**")
        st.caption("Adapts to payment patterns")
        st.write("**⚡ Real-Time Analysis**")
        st.caption("< 2 seconds per payment")
        st.write("**🔗 Graph Context**")
        st.caption("Rich relational insights")
    
    with col3:
        st.write("**🤖 Autonomous Agents**")
        st.caption("No hardcoded rules")
        st.write("**📈 Continuous Learning**")
        st.caption("Improves over time")
        st.write("**🛡️ Safety First**")
        st.caption("Conservative flagging")
    
    st.divider()
    
    # Configuration
    st.header("⚙️ Current Configuration")
    
    config = get_config()
    
    with st.expander("🔧 System Settings"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Pattern Learning**")
            st.code(f"""
Min Support: {config.pattern_learning_min_support} cases
Min Success Rate: {config.pattern_learning_min_success_rate:.0%}
            """)
        
        with col2:
            st.write("**Pattern Matching**")
            st.code(f"""
Confidence Threshold: {config.pattern_matching_confidence_threshold:.0%}
Min Success Rate: {config.pattern_matching_min_success_rate:.0%}
            """)
        
        st.write("**Infrastructure**")
        st.code(f"""
API URL: {config.api_url}
Neo4j: {config.neo4j_uri}
LLM Model: {config.model_name}
        """)
    
    st.divider()
    
    # Quick Start
    st.header("🚀 Quick Start")
    
    st.write("**Step 1: Verify Data**")
    st.write("Check the home dashboard to ensure baselines are created from historical data.")
    
    st.write("**Step 2: Learn Patterns (Optional)**")
    st.write("Navigate to Pattern Learning to discover failure remediation patterns.")
    
    st.write("**Step 3: Process Payments**")
    st.write("Submit new payments via Anomaly Detection page to see real-time analysis.")
    
    # Action buttons
    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Back to Dashboard", use_container_width=True):
            st.session_state.page = "Home"
            st.rerun()
    with col2:
        if st.button("Try Demo →", use_container_width=True, type="primary"):
            st.session_state.page = "Anomaly Detection"
            st.rerun()

