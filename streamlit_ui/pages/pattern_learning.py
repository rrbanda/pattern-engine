"""Pattern Learning page."""

import streamlit as st
import time
from datetime import datetime
from typing import Dict, Any

from ..api_client import get_api_client
from ..config import get_config
from ..components.patterns import display_patterns_list, display_patterns_summary
from ..components.metrics import display_learning_progress


def render():
    """Render the Pattern Learning page."""
    
    st.header("🔍 Normal Behavior Pattern Learning")
    st.write("Analyze historical payment data to learn normal transaction behavior")
    st.caption("Establish baseline patterns for transaction sizes, frequencies, destinations, currencies, and timing")
    
    # Demo instructions
    st.info("""
    **📋 What this does:**
    - Queries 200+ historical payments from Neo4j graph database
    - Analyzes normal payment behavior (amounts, frequencies, destinations, timing)
    - Discovers patterns: "Normal transactions to Country X are typically $Y with Currency Z"
    - Establishes baseline for anomaly detection
    
    ⏱️ **Takes ~10 seconds** - Watch the agent discover normal patterns!
    """)
    
    config = get_config()
    api_client = get_api_client()
    
    # Display configuration
    with st.expander("⚙️ Configuration"):
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Neo4j URI:** `{config.neo4j_uri}`")
            st.write(f"**Model:** `{config.model_name}`")
        with col2:
            st.write(f"**Min Support:** {config.pattern_learning_min_support} cases")
            st.write(f"**Min Success Rate:** {config.pattern_learning_min_success_rate:.0%}")
    
    st.divider()
    
    # Learning button
    col1, col2 = st.columns([1, 3])
    with col1:
        start_learning = st.button("🚀 Start Learning", type="primary", use_container_width=True)
    
    with col2:
        st.caption("Agent will query Neo4j graph and discover automation patterns")
    
    # Learning execution
    if start_learning:
        run_pattern_learning()
    
    # Display results if available
    if 'learning_results' in st.session_state and st.session_state.learning_results:
        st.divider()
        display_learning_results(st.session_state.learning_results)


def run_pattern_learning():
    """Execute pattern learning and display progress."""
    
    api_client = get_api_client()
    
    # Create containers for live updates
    status_container = st.empty()
    progress_container = st.empty()
    
    # Show API endpoint being called
    config = get_config()
    st.info(f"🔗 Calling Agentic Platform API: `{config.api_url}/threads/{{thread_id}}/runs/stream`")
    
    agent_activity = st.expander("🤖 Agent Activity (Real-time from API)", expanded=True)
    
    try:
        status_container.info("🔄 Starting Pattern Learner Agent...")
        
        patterns_discovered = 0
        learned_patterns = []
        
        # Stream results
        with agent_activity:
            activity_log = st.empty()
            activities = []
            
            for event in api_client.run_pattern_learning():
                # Handle different event types
                event_type = event.get('_event_type', '')
                
                # Log all events for debugging (show it's real API calls)
                activities.append(f"[{event_type}] Received event at {datetime.now().strftime('%H:%M:%S')}")
                
                # Show raw event data for proof it's not hardcoded
                if event_type == 'values' and len(activities) < 5:
                    activities.append(f"   Raw data keys: {list(event.keys())[:5]}")
                
                if event_type == 'values':
                    # Update from stream - check for patterns
                    patterns = event.get('learned_patterns', [])
                    if patterns:
                        patterns_discovered = len(patterns)
                        learned_patterns = patterns
                        activities.append(f"✓ Discovered {patterns_discovered} patterns!")
                    
                    # Check for current step
                    step = event.get('current_step', '')
                    if step:
                        activities.append(f"✓ Step: {step.replace('_', ' ').title()}")
                    
                    # Check patterns_discovered count
                    count = event.get('patterns_discovered', 0)
                    if count > 0:
                        patterns_discovered = count
                        activities.append(f"✓ Pattern count: {count}")
                    
                    # Update activity log
                    activity_log.text("\n".join(activities[-15:]))  # Show last 15
                    
                    # Update progress
                    with progress_container:
                        display_learning_progress(patterns_discovered)
                
                elif event_type == 'metadata':
                    run_id = event.get('run_id', 'unknown')
                    activities.append(f"▶ Run started: {run_id[:8]}...")
                    activity_log.text("\n".join(activities[-15:]))
                
                elif event_type == 'error':
                    error_msg = event.get('message', 'Unknown error')
                    activities.append(f" Error: {error_msg}")
                    activity_log.text("\n".join(activities[-15:]))
                    st.error(f" Error: {error_msg}")
                    return
        
        # Success
        status_container.success(f" Learning complete! Discovered {patterns_discovered} patterns")
        
        # Store results
        st.session_state.learning_results = {
            'patterns': learned_patterns,
            'count': patterns_discovered
        }
        
        # Trigger rerun to display results
        time.sleep(0.5)
        st.rerun()
    
    except Exception as e:
        status_container.error(f" Error: {str(e)}")
        st.error("Make sure the agentic platform API server is running on the configured port")


def display_learning_results(results: Dict[str, Any]):
    """Display learning results."""
    
    st.subheader("📊 Learning Results")
    
    patterns = results.get('patterns', [])
    
    if not patterns:
        st.info("No patterns discovered")
        return
    
    # Summary metrics
    display_patterns_summary(patterns)
    
    st.divider()
    
    # Pattern list with filters
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("📋 Discovered Patterns")
    
    with col2:
        sort_by = st.selectbox(
            "Sort by",
            ["Confidence", "Support", "Success Rate", "Name"],
            index=0
        )
    
    # Sort patterns
    if sort_by == "Confidence":
        patterns = sorted(patterns, key=lambda p: p.get('confidence_score', 0), reverse=True)
    elif sort_by == "Support":
        patterns = sorted(patterns, key=lambda p: p.get('support_count', 0), reverse=True)
    elif sort_by == "Success Rate":
        patterns = sorted(patterns, key=lambda p: p.get('success_rate', 0), reverse=True)
    else:  # Name
        patterns = sorted(patterns, key=lambda p: p.get('pattern_name', ''))
    
    # Display patterns
    display_patterns_list(patterns)
    
    # Export option
    st.divider()
    if st.button("💾 Export Patterns (JSON)"):
        import json
        json_str = json.dumps(patterns, indent=2, default=str)
        st.download_button(
            "Download JSON",
            data=json_str,
            file_name="patterns.json",
            mime="application/json"
        )

