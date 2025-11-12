"""Home page with live dashboard."""

import streamlit as st
from datetime import datetime, timedelta

from streamlit_ui.api_client import get_api_client
from streamlit_ui.config import get_config
from src.utils.neo4j_client import get_neo4j_client


def render():
    """Render the Home page - clean dashboard view."""
    
    # Hero section - compact at top
    st.markdown("""
        <div style='text-align: center; padding: 0.5rem 0 0.5rem 0;'>
            <h1 style='font-size: 2.2rem; margin-bottom: 0.3rem;'>
                🛡️ Payment Anomaly Detection
            </h1>
            <p style='font-size: 1rem; color: #888; margin-top: 0; margin-bottom: 0.3rem;'>
                AI-Powered Monitoring for Fraud Prevention & Compliance
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Quick Actions label without box
    st.markdown("""
        <div style='margin: 0.5rem 0 0.5rem 0;'>
            <h4 style='margin: 0; font-size: 1rem; font-weight: 600; color: #FF6B6B;'>🚀 Quick Actions</h4>
        </div>
    """, unsafe_allow_html=True)
    
    # Buttons - compact layout
    col1, col2, col3 = st.columns([2, 2, 1], gap="medium")
    with col1:
        if st.button("🔍 Process Payment", use_container_width=True, type="primary", key="home_process"):
            st.session_state.page = "Anomaly Detection"
            st.rerun()
    with col2:
        if st.button("📚 Learn Patterns", use_container_width=True, type="secondary", key="home_learn"):
            st.session_state.page = "Pattern Learning"
            st.rerun()
    with col3:
        if st.button("ℹ️ About", use_container_width=True, type="secondary", key="home_about"):
            st.session_state.page = "About"
            st.rerun()
    
    # System status header - ultra-compact spacing
    st.markdown("""
        <div style='margin: 0.6rem 0 0.6rem 0;'>
            <h3 style='margin-bottom: 0.2rem; font-size: 1.2rem;'>📊 System Overview</h3>
            <p style='color: #888; font-size: 0.8rem; margin-top: 0;'>
                Real-time monitoring metrics from Neo4j graph database
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # System status + Key metrics in cards
    display_compact_status_and_metrics()
    
    # Activity tabs - minimal top margin
    st.markdown("<div style='margin-top: 0.8rem;'></div>", unsafe_allow_html=True)
    display_activity_tabs()


def display_compact_status_and_metrics():
    """Display system status and key metrics in enhanced card view."""
    
    api_client = get_api_client()
    config = get_config()
    
    try:
        client = get_neo4j_client()
        
        # Metrics in a card layout with better visual separation
        col1, col2, col3, col4, col5 = st.columns(5, gap="medium")
        
        with col1:
            # API status with color indicator - compact padding
            api_healthy = api_client.check_health()
            if api_healthy:
                st.markdown("""
                    <div style='background: rgba(0, 200, 83, 0.1); padding: 0.6rem; border-radius: 6px; 
                                border-left: 3px solid #00C853; text-align: center;'>
                        <div style='font-size: 0.7rem; color: #888; margin-bottom: 0.2rem;'>API</div>
                        <div style='font-size: 1.2rem; font-weight: bold; color: #00C853;'>●</div>
                        <div style='font-size: 0.8rem; margin-top: 0.2rem;'>Online</div>
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                    <div style='background: rgba(244, 67, 54, 0.1); padding: 0.6rem; border-radius: 6px; 
                                border-left: 3px solid #F44336; text-align: center;'>
                        <div style='font-size: 0.7rem; color: #888; margin-bottom: 0.2rem;'>API</div>
                        <div style='font-size: 1.2rem; font-weight: bold; color: #F44336;'>●</div>
                        <div style='font-size: 0.8rem; margin-top: 0.2rem;'>Offline</div>
                    </div>
                """, unsafe_allow_html=True)
        
        with col2:
            # Total payments - compact
            result = client.execute_read_query("MATCH (p:Payment) RETURN count(p) as total")
            total = result[0].get("total", 0) if result else 0
            st.markdown(f"""
                <div style='background: rgba(255, 107, 107, 0.1); padding: 0.6rem; border-radius: 6px; 
                            border-left: 3px solid #FF6B6B; text-align: center;'>
                    <div style='font-size: 0.7rem; color: #888; margin-bottom: 0.2rem;'>Payments</div>
                    <div style='font-size: 1.6rem; font-weight: bold;'>{total:,}</div>
                    <div style='font-size: 0.7rem; color: #888; margin-top: 0.2rem;'>Total</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            # Baselines - compact
            result = client.execute_read_query("MATCH (b:Baseline) RETURN count(b) as total")
            baselines = result[0].get("total", 0) if result else 0
            st.markdown(f"""
                <div style='background: rgba(41, 182, 246, 0.1); padding: 0.6rem; border-radius: 6px; 
                            border-left: 3px solid #29B6F6; text-align: center;'>
                    <div style='font-size: 0.7rem; color: #888; margin-bottom: 0.2rem;'>Baselines</div>
                    <div style='font-size: 1.6rem; font-weight: bold;'>{baselines}</div>
                    <div style='font-size: 0.7rem; color: #888; margin-top: 0.2rem;'>Computed</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col4:
            # Sanctioned entities - compact
            result = client.execute_read_query("MATCH (s:SanctionedEntity) RETURN count(s) as total")
            sanctioned = result[0].get("total", 0) if result else 0
            st.markdown(f"""
                <div style='background: rgba(244, 67, 54, 0.1); padding: 0.6rem; border-radius: 6px; 
                            border-left: 3px solid #F44336; text-align: center;'>
                    <div style='font-size: 0.7rem; color: #888; margin-bottom: 0.2rem;'>Sanctioned</div>
                    <div style='font-size: 1.6rem; font-weight: bold; color: #F44336;'>{sanctioned}</div>
                    <div style='font-size: 0.7rem; color: #00C853; margin-top: 0.2rem;'>↑ Blocked</div>
                </div>
            """, unsafe_allow_html=True)
        
        with col5:
            # Patterns - compact
            result = client.execute_read_query("MATCH (p:Pattern) RETURN count(p) as total")
            patterns = result[0].get("total", 0) if result else 0
            st.markdown(f"""
                <div style='background: rgba(255, 167, 38, 0.1); padding: 0.6rem; border-radius: 6px; 
                            border-left: 3px solid #FFA726; text-align: center;'>
                    <div style='font-size: 0.7rem; color: #888; margin-bottom: 0.2rem;'>Patterns</div>
                    <div style='font-size: 1.6rem; font-weight: bold;'>{patterns}</div>
                    <div style='font-size: 0.7rem; color: #888; margin-top: 0.2rem;'>Learned</div>
                </div>
            """, unsafe_allow_html=True)
    
    except Exception as e:
        st.error(f"❌ Cannot connect to Neo4j: {str(e)[:50]}...")
        st.info("💡 **Ensure Neo4j is running:**\n\n`oc port-forward -n payments svc/payments-db 7687:7687`")


def display_activity_tabs():
    """Display activity in compact tabs."""
    
    try:
        client = get_neo4j_client()
        
        tab1, tab2, tab3 = st.tabs(["📊 Activity", "📈 Coverage", "🏢 Details"])
        
        with tab1:
            # Top activity in two columns - ultra-compact
            st.markdown("<div style='margin-top: -0.5rem;'></div>", unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("<p style='font-weight: 600; font-size: 0.9rem; margin-bottom: 0.3rem;'>🏢 Top Counterparties</p>", unsafe_allow_html=True)
                result = client.execute_read_query("""
                    MATCH (cp:Counterparty)-[:HAS_BASELINE]->(b:Baseline)
                    RETURN cp.name as name, b.payment_count as count, b.avg_amount as avg
                    ORDER BY b.payment_count DESC LIMIT 3
                """)
                if result:
                    for r in result:
                        st.markdown(f"<div style='font-size: 0.85rem; margin: 0.15rem 0;'>• {r.get('name')}: {r.get('count')} payments</div>", unsafe_allow_html=True)
                else:
                    st.caption("No data yet")
            
            with col2:
                st.markdown("<p style='font-weight: 600; font-size: 0.9rem; margin-bottom: 0.3rem;'>💳 Top Accounts</p>", unsafe_allow_html=True)
                result = client.execute_read_query("""
                    MATCH (sa:SourceAccount)-[:HAS_BASELINE]->(b:Baseline)
                    RETURN sa.account_id as account, b.total_volume as volume
                    ORDER BY b.total_volume DESC LIMIT 3
                """)
                if result:
                    for r in result:
                        st.markdown(f"<div style='font-size: 0.85rem; margin: 0.15rem 0;'>• {r.get('account')}: ${r.get('volume'):,.0f}</div>", unsafe_allow_html=True)
                else:
                    st.caption("No data yet")
        
        with tab2:
            # Data coverage metrics - compact
            st.markdown("<div style='margin-top: -0.5rem;'></div>", unsafe_allow_html=True)
            col1, col2, col3 = st.columns(3)
            
            with col1:
                result = client.execute_read_query("""
                    MATCH (cp:Counterparty)
                    OPTIONAL MATCH (cp)-[:HAS_BASELINE]->(b:Baseline)
                    RETURN count(cp) as total, count(b) as with_baseline
                """)
                if result:
                    total = result[0].get("total", 0)
                    with_bl = result[0].get("with_baseline", 0)
                    cov = (with_bl / total * 100) if total > 0 else 0
                    st.markdown(f"<p style='font-size: 0.8rem; color: #888; margin: 0;'>Counterparties</p>", unsafe_allow_html=True)
                    st.markdown(f"<p style='font-size: 1.5rem; font-weight: bold; margin: 0.2rem 0;'>{cov:.0f}%</p>", unsafe_allow_html=True)
                    st.progress(cov / 100)
            
            with col2:
                result = client.execute_read_query("""
                    MATCH (sa:SourceAccount)
                    OPTIONAL MATCH (sa)-[:HAS_BASELINE]->(b:Baseline)
                    RETURN count(sa) as total, count(b) as with_baseline
                """)
                if result:
                    total = result[0].get("total", 0)
                    with_bl = result[0].get("with_baseline", 0)
                    cov = (with_bl / total * 100) if total > 0 else 0
                    st.markdown(f"<p style='font-size: 0.8rem; color: #888; margin: 0;'>Accounts</p>", unsafe_allow_html=True)
                    st.markdown(f"<p style='font-size: 1.5rem; font-weight: bold; margin: 0.2rem 0;'>{cov:.0f}%</p>", unsafe_allow_html=True)
                    st.progress(cov / 100)
            
            with col3:
                st.markdown(f"<p style='font-size: 0.8rem; color: #888; margin: 0;'>Data Status</p>", unsafe_allow_html=True)
                st.markdown(f"<p style='font-size: 1.5rem; font-weight: bold; margin: 0.2rem 0;'> Ready</p>", unsafe_allow_html=True)
                st.progress(1.0)
        
        with tab3:
            # Additional details - compact
            st.markdown("<div style='margin-top: -0.5rem;'></div>", unsafe_allow_html=True)
            with st.expander("🔍 View Full Statistics", expanded=False):
                result = client.execute_read_query("""
                    MATCH (n) 
                    RETURN labels(n)[0] as type, count(n) as count 
                    ORDER BY count DESC LIMIT 8
                """)
                if result:
                    st.markdown("<p style='font-weight: 600; font-size: 0.9rem; margin-bottom: 0.3rem;'>Node Counts:</p>", unsafe_allow_html=True)
                    for r in result:
                        st.markdown(f"<div style='font-size: 0.85rem; margin: 0.15rem 0;'>• {r.get('type')}: {r.get('count'):,}</div>", unsafe_allow_html=True)
    
    except Exception as e:
        st.error(f"❌ Neo4j connection error")



