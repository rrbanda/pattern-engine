"""About page with system information and documentation."""

import streamlit as st
from streamlit_ui.config import get_config


def render():
    """Render the About page."""
    
    # Custom CSS for compact layout
    st.markdown("""
        <style>
        /* Compact elements */
        .element-container {
            margin-bottom: 0.3rem !important;
        }
        .streamlit-expanderHeader {
            padding: 0.5rem !important;
            font-size: 0.95rem !important;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Title - pushed to top
    st.markdown("""
        <div style='margin-top: -1rem;'>
            <h1 style='margin-bottom: 0.3rem; font-size: 2rem;'>ℹ️ About This System</h1>
            <p style='color: #888; font-size: 0.9rem; margin-top: 0; margin-bottom: 0.5rem;'>
                AI-Powered Payment Anomaly Detection & Fraud Prevention
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Use Case - compact
    st.markdown("""
        <h2 style='margin-top: 0.5rem; margin-bottom: 0.4rem; font-size: 1.3rem;'>🎯 Use Case</h2>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    **AI-Powered Anomaly Engine** for monitoring outgoing payments and automatically flagging 
    transactions that deviate from normal patterns.
    """)
    
    with st.expander("📋 What We Analyze", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            - 💰 Transaction sizes and amounts
            - 📊 Payment frequencies and volumes
            - 🌍 Destinations and counterparties
            """)
        with col2:
            st.markdown("""
            - 💱 Currencies and types
            - ⏰ Timing and business hours
            - 🚨 Sanctions & compliance
            """)
    
    st.info("**🎯 Detects:** Operational errors, fraud attempts, and system misconfigurations **BEFORE** they cause financial loss or compliance violations.")
    
    st.markdown("<div style='margin: 0.8rem 0;'></div>", unsafe_allow_html=True)
    
    # How It Works
    st.markdown("""
        <h2 style='margin-top: 0.5rem; margin-bottom: 0.6rem; font-size: 1.3rem;'>⚙️ How It Works</h2>
    """, unsafe_allow_html=True)
    
    with st.expander("🔍 Anomaly Detection (Primary)", expanded=True):
        st.markdown("**Step 1: Baseline Learning**")
        st.caption("Build behavioral profiles from historical payment data")
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("""
            - **Counterparty profiles**: Avg amounts, hours
            - **Account profiles**: Volumes, frequencies
            """)
        with col2:
            st.markdown("""
            - **Statistical models**: Mean, std dev, Z-scores
            - **Risk patterns**: Anomaly thresholds
            """)
        
        st.markdown("<div style='margin: 0.5rem 0;'></div>", unsafe_allow_html=True)
        st.markdown("**Step 2: Real-Time Analysis**")
        st.caption("When a new payment arrives:")
        st.markdown("""
        1. **Sanctions Check**: Validate against blocked entities ⚠️
        2. **Baseline Retrieval**: Get history from Neo4j
        3. **Anomaly Scoring**: Compute Z-scores (amount, timing, geography)
        4. **Risk Assessment**: Classify as LOW/MEDIUM/HIGH
        """)
        
        st.markdown("<div style='margin: 0.5rem 0;'></div>", unsafe_allow_html=True)
        st.markdown("**Step 3: Intelligent Routing**")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("🔴 **HIGH RISK**")
            st.caption("Manual review")
        with col2:
            st.markdown("🟡 **MEDIUM**")
            st.caption("Context-dependent")
        with col3:
            st.markdown("🟢 **LOW RISK**")
            st.caption("Auto-process")
        
        st.markdown("<div style='margin: 0.5rem 0;'></div>", unsafe_allow_html=True)
        st.code("""Example: Statistical Anomaly
Payment: $150K to "Company-30" (typical: $5K ± $2K)
Z-Score: 48.3σ (EXTREME outlier)
Action: FLAGGED for manual review
Result: Fraud caught before processing""", language="text")
    
    with st.expander("⚡ Failure Remediation (Extension)", expanded=False):
        st.markdown("""
        When payments pass anomaly checks but fail due to technical errors, 
        the system learns and auto-fixes common issues:
        """)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("**🔍 Learn**")
            st.caption("Analyze error patterns")
        with col2:
            st.markdown("**🎯 Match**")
            st.caption("Match to solutions")
        with col3:
            st.markdown("**⚡ Execute**")
            st.caption("Auto-fix safely")
        
        st.info("**Example**: `ERR_ROUTING` → Auto-reroute via alternate correspondent bank")
    
    st.markdown("<div style='margin: 0.8rem 0;'></div>", unsafe_allow_html=True)
    
    # Architecture
    st.markdown("""
        <h2 style='margin-top: 0.5rem; margin-bottom: 0.6rem; font-size: 1.3rem;'>🏗️ System Architecture</h2>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2, gap="medium")
    
    with col1:
        st.markdown("""
            <div style='background: rgba(99, 102, 241, 0.1); padding: 1rem; border-radius: 8px; 
                        border-left: 3px solid #6366F1; height: 100%;'>
                <h3 style='margin-top: 0; font-size: 1.1rem;'>🤖 Agentic Components</h3>
                <p style='font-size: 0.85rem; color: #888; margin: 0.3rem 0 0.8rem 0;'>Autonomous ReAct Agents</p>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        - 🔍 **Anomaly Detector**: Analyzes ALL payments
        - 🧠 **Pattern Learner**: Discovers patterns
        - 🎯 **Pattern Matcher**: Matches solutions
        - ⚡ **Action Executor**: Executes fixes safely
        """)
    
    with col2:
        st.markdown("""
            <div style='background: rgba(16, 185, 129, 0.1); padding: 1rem; border-radius: 8px; 
                        border-left: 3px solid #10B981; height: 100%;'>
                <h3 style='margin-top: 0; font-size: 1.1rem;'>💾 Data & Storage</h3>
                <p style='font-size: 0.85rem; color: #888; margin: 0.3rem 0 0.8rem 0;'>Neo4j Graph Database</p>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        - 📊 Historical payment data
        - 📈 Behavioral baselines
        - 👥 Counterparty & account profiles
        - 🚨 Sanctioned entity lists
        - 🔗 Pattern relationships
        """)
    
    st.markdown("<div style='margin: 0.8rem 0;'></div>", unsafe_allow_html=True)
    
    # Key Features
    st.markdown("""
        <h2 style='margin-top: 0.5rem; margin-bottom: 0.6rem; font-size: 1.3rem;'>✨ Key Features</h2>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3, gap="small")
    
    with col1:
        st.markdown("""
            <div style='background: rgba(239, 68, 68, 0.1); padding: 0.6rem; border-radius: 6px; 
                        border-left: 3px solid #EF4444; margin-bottom: 0.5rem;'>
                <div style='font-weight: 600; font-size: 0.9rem;'>🎯 Proactive Detection</div>
                <div style='font-size: 0.75rem; color: #888; margin-top: 0.2rem;'>Catch fraud BEFORE processing</div>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
            <div style='background: rgba(59, 130, 246, 0.1); padding: 0.6rem; border-radius: 6px; 
                        border-left: 3px solid #3B82F6; margin-bottom: 0.5rem;'>
                <div style='font-weight: 600; font-size: 0.9rem;'>📊 Statistical Models</div>
                <div style='font-size: 0.75rem; color: #888; margin-top: 0.2rem;'>Z-scores, outlier detection</div>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
            <div style='background: rgba(245, 158, 11, 0.1); padding: 0.6rem; border-radius: 6px; 
                        border-left: 3px solid #F59E0B; margin-bottom: 0.5rem;'>
                <div style='font-weight: 600; font-size: 0.9rem;'>🚨 Compliance Checks</div>
                <div style='font-size: 0.75rem; color: #888; margin-top: 0.2rem;'>Sanctioned entity blocking</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div style='background: rgba(139, 92, 246, 0.1); padding: 0.6rem; border-radius: 6px; 
                        border-left: 3px solid #8B5CF6; margin-bottom: 0.5rem;'>
                <div style='font-weight: 600; font-size: 0.9rem;'>🧠 Behavioral Learning</div>
                <div style='font-size: 0.75rem; color: #888; margin-top: 0.2rem;'>Adapts to payment patterns</div>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
            <div style='background: rgba(16, 185, 129, 0.1); padding: 0.6rem; border-radius: 6px; 
                        border-left: 3px solid #10B981; margin-bottom: 0.5rem;'>
                <div style='font-weight: 600; font-size: 0.9rem;'>⚡ Real-Time Analysis</div>
                <div style='font-size: 0.75rem; color: #888; margin-top: 0.2rem;'>< 2 seconds per payment</div>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
            <div style='background: rgba(236, 72, 153, 0.1); padding: 0.6rem; border-radius: 6px; 
                        border-left: 3px solid #EC4899; margin-bottom: 0.5rem;'>
                <div style='font-weight: 600; font-size: 0.9rem;'>🔗 Graph Context</div>
                <div style='font-size: 0.75rem; color: #888; margin-top: 0.2rem;'>Rich relational insights</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
            <div style='background: rgba(20, 184, 166, 0.1); padding: 0.6rem; border-radius: 6px; 
                        border-left: 3px solid #14B8A6; margin-bottom: 0.5rem;'>
                <div style='font-weight: 600; font-size: 0.9rem;'>🤖 Autonomous Agents</div>
                <div style='font-size: 0.75rem; color: #888; margin-top: 0.2rem;'>No hardcoded rules</div>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
            <div style='background: rgba(99, 102, 241, 0.1); padding: 0.6rem; border-radius: 6px; 
                        border-left: 3px solid #6366F1; margin-bottom: 0.5rem;'>
                <div style='font-weight: 600; font-size: 0.9rem;'>📈 Continuous Learning</div>
                <div style='font-size: 0.75rem; color: #888; margin-top: 0.2rem;'>Improves over time</div>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("""
            <div style='background: rgba(107, 114, 128, 0.1); padding: 0.6rem; border-radius: 6px; 
                        border-left: 3px solid #6B7280; margin-bottom: 0.5rem;'>
                <div style='font-weight: 600; font-size: 0.9rem;'>🛡️ Safety First</div>
                <div style='font-size: 0.75rem; color: #888; margin-top: 0.2rem;'>Conservative flagging</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<div style='margin: 0.8rem 0;'></div>", unsafe_allow_html=True)
    
    # Configuration
    st.markdown("""
        <h2 style='margin-top: 0.5rem; margin-bottom: 0.6rem; font-size: 1.3rem;'>⚙️ Current Configuration</h2>
    """, unsafe_allow_html=True)
    
    config = get_config()
    
    with st.expander("🔧 View System Settings", expanded=False):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**Pattern Learning**")
            st.caption(f"Min Support: {config.pattern_learning_min_support} cases")
            st.caption(f"Min Success Rate: {config.pattern_learning_min_success_rate:.0%}")
        
        with col2:
            st.markdown("**Pattern Matching**")
            st.caption(f"Confidence: {config.pattern_matching_confidence_threshold:.0%}")
            st.caption(f"Success Rate: {config.pattern_matching_min_success_rate:.0%}")
        
        with col3:
            st.markdown("**Infrastructure**")
            st.caption(f"Model: {config.model_name}")
            st.caption(f"Neo4j: Connected")
    
    st.markdown("<div style='margin: 0.8rem 0;'></div>", unsafe_allow_html=True)
    
    # Quick Start - numbered steps
    st.markdown("""
        <h2 style='margin-top: 0.5rem; margin-bottom: 0.6rem; font-size: 1.3rem;'>🚀 Quick Start</h2>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3, gap="small")
    
    with col1:
        st.markdown("""
            <div style='background: rgba(99, 102, 241, 0.1); padding: 0.8rem; border-radius: 6px; 
                        border-left: 3px solid #6366F1; text-align: center;'>
                <div style='font-size: 2rem; margin-bottom: 0.3rem;'>1️⃣</div>
                <div style='font-weight: 600; font-size: 0.95rem; margin-bottom: 0.3rem;'>Verify Data</div>
                <div style='font-size: 0.8rem; color: #888;'>Check dashboard for baselines</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div style='background: rgba(16, 185, 129, 0.1); padding: 0.8rem; border-radius: 6px; 
                        border-left: 3px solid #10B981; text-align: center;'>
                <div style='font-size: 2rem; margin-bottom: 0.3rem;'>2️⃣</div>
                <div style='font-weight: 600; font-size: 0.95rem; margin-bottom: 0.3rem;'>Learn Patterns</div>
                <div style='font-size: 0.8rem; color: #888;'>Optional: Discover patterns</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
            <div style='background: rgba(239, 68, 68, 0.1); padding: 0.8rem; border-radius: 6px; 
                        border-left: 3px solid #EF4444; text-align: center;'>
                <div style='font-size: 2rem; margin-bottom: 0.3rem;'>3️⃣</div>
                <div style='font-weight: 600; font-size: 0.95rem; margin-bottom: 0.3rem;'>Process Payments</div>
                <div style='font-size: 0.8rem; color: #888;'>See real-time analysis</div>
            </div>
        """, unsafe_allow_html=True)
    
    # Action buttons - minimal spacing
    st.markdown("<div style='margin: 1rem 0 0.5rem 0;'></div>", unsafe_allow_html=True)
    col1, col2 = st.columns(2, gap="medium")
    with col1:
        if st.button("← Back to Dashboard", use_container_width=True):
            st.session_state.page = "Home"
            st.rerun()
    with col2:
        if st.button("Try Demo →", use_container_width=True, type="primary"):
            st.session_state.page = "Anomaly Detection"
            st.rerun()

