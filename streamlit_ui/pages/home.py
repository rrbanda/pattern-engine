"""Home page with live dashboard."""

import streamlit as st
from datetime import datetime, timedelta

from ..api_client import get_api_client
from ..config import get_config
from src.utils.neo4j_client import get_neo4j_client


def render():
    """Render the Home page - clean dashboard view."""
    
    st.title("🛡️ Payment Anomaly Detection")
    
    # Quick Actions at top (most important)
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        if st.button("🔍 Process Payment", use_container_width=True, type="primary"):
            st.session_state.page = "Anomaly Detection"
            st.rerun()
    with col2:
        if st.button("📚 Learn Patterns", use_container_width=True, type="secondary"):
            st.session_state.page = "Pattern Learning"
            st.rerun()
    with col3:
        if st.button("ℹ️ About", use_container_width=True, type="secondary"):
            st.session_state.page = "About"
            st.rerun()
    
    st.divider()
    
    # System status + Key metrics in one row
    display_compact_status_and_metrics()
    
    st.divider()
    
    # Activity tabs (less scrolling)
    display_activity_tabs()


def display_compact_status_and_metrics():
    """Display system status and key metrics in compact view."""
    
    api_client = get_api_client()
    config = get_config()
    
    try:
        client = get_neo4j_client()
        
        # Single row with all key info
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            # API status
            api_healthy = api_client.check_health()
            if api_healthy:
                st.metric("API", "✅ Online")
            else:
                st.metric("API", "❌ Offline")
        
        with col2:
            # Total payments
            result = client.execute_read_query("MATCH (p:Payment) RETURN count(p) as total")
            total = result[0].get("total", 0) if result else 0
            st.metric("Payments", f"{total:,}")
        
        with col3:
            # Baselines
            result = client.execute_read_query("MATCH (b:Baseline) RETURN count(b) as total")
            baselines = result[0].get("total", 0) if result else 0
            st.metric("Baselines", baselines)
        
        with col4:
            # Sanctioned
            result = client.execute_read_query("MATCH (s:SanctionedEntity) RETURN count(s) as total")
            sanctioned = result[0].get("total", 0) if result else 0
            st.metric("Sanctioned", sanctioned, delta="Blocked")
        
        with col5:
            # Patterns
            result = client.execute_read_query("MATCH (p:Pattern) RETURN count(p) as total")
            patterns = result[0].get("total", 0) if result else 0
            st.metric("Patterns", patterns)
    
    except Exception as e:
        st.error(f"❌ Cannot connect to Neo4j: {str(e)[:50]}...")
        st.info("💡 Ensure Neo4j is running: `oc port-forward -n payments svc/payments-db 7687:7687`")


def display_activity_tabs():
    """Display activity in compact tabs."""
    
    try:
        client = get_neo4j_client()
        
        tab1, tab2, tab3 = st.tabs(["📊 Activity", "📈 Coverage", "🏢 Details"])
        
        with tab1:
            # Top activity in two columns
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**🏢 Top Counterparties**")
                result = client.execute_read_query("""
                    MATCH (cp:Counterparty)-[:HAS_BASELINE]->(b:Baseline)
                    RETURN cp.name as name, b.payment_count as count, b.avg_amount as avg
                    ORDER BY b.payment_count DESC LIMIT 5
                """)
                if result:
                    for r in result:
                        st.write(f"• {r.get('name')}: {r.get('count')} payments")
                else:
                    st.info("No data yet")
            
            with col2:
                st.markdown("**💳 Top Accounts**")
                result = client.execute_read_query("""
                    MATCH (sa:SourceAccount)-[:HAS_BASELINE]->(b:Baseline)
                    RETURN sa.account_id as account, b.total_volume as volume
                    ORDER BY b.total_volume DESC LIMIT 5
                """)
                if result:
                    for r in result:
                        st.write(f"• {r.get('account')}: ${r.get('volume'):,.0f}")
                else:
                    st.info("No data yet")
        
        with tab2:
            # Data coverage metrics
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
                    st.metric("Counterparties", f"{cov:.0f}%")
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
                    st.metric("Accounts", f"{cov:.0f}%")
                    st.progress(cov / 100)
            
            with col3:
                st.metric("Data Status", "✅ Ready")
                st.progress(1.0)
        
        with tab3:
            # Additional details if needed
            with st.expander("🔍 View Full Statistics"):
                result = client.execute_read_query("""
                    MATCH (n) 
                    RETURN labels(n)[0] as type, count(n) as count 
                    ORDER BY count DESC LIMIT 10
                """)
                if result:
                    st.write("**Node Counts:**")
                    for r in result:
                        st.write(f"• {r.get('type')}: {r.get('count'):,}")
    
    except Exception as e:
        st.error(f"❌ Neo4j connection error")



