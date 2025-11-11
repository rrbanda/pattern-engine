"""Components for displaying patterns."""

import streamlit as st
from typing import Dict, List, Any


def display_pattern_card(pattern: Dict[str, Any]):
    """Display a single pattern as a card."""
    
    with st.container():
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.markdown(f"**{pattern.get('pattern_name', 'Unknown')}**")
            st.caption(pattern.get('description', 'No description'))
        
        with col2:
            confidence = pattern.get('confidence_score', 0)
            st.metric("Confidence", f"{confidence:.0%}")
        
        with col3:
            support = pattern.get('support_count', 0)
            st.metric("Support", support)
        
        # Expandable details
        with st.expander("📋 Pattern Details"):
            st.write("**Recommended Action:**", pattern.get('recommended_action', 'N/A'))
            st.write("**Success Rate:**", f"{pattern.get('success_rate', 0):.0%}")
            
            # Conditions
            conditions = pattern.get('conditions', [])
            if conditions:
                st.write("**Conditions:**")
                for cond in conditions:
                    st.write(f"  • {cond.get('description', cond)}")
            
            # Example cases
            examples = pattern.get('example_payment_ids', [])
            if examples:
                st.write(f"**Example Cases:** {', '.join(examples[:3])}")
            
            # Reasoning
            reasoning = pattern.get('reasoning', '')
            if reasoning:
                st.write("**Reasoning:**")
                st.info(reasoning)


def display_patterns_list(patterns: List[Dict[str, Any]]):
    """Display a list of patterns."""
    
    if not patterns:
        st.info("No patterns to display")
        return
    
    st.write(f"**{len(patterns)} patterns discovered:**")
    
    for i, pattern in enumerate(patterns):
        with st.container():
            display_pattern_card(pattern)
            if i < len(patterns) - 1:
                st.divider()


def display_patterns_summary(patterns: List[Dict[str, Any]]):
    """Display summary statistics for patterns."""
    
    if not patterns:
        return
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Patterns", len(patterns))
    
    with col2:
        avg_confidence = sum(p.get('confidence_score', 0) for p in patterns) / len(patterns)
        st.metric("Avg Confidence", f"{avg_confidence:.0%}")
    
    with col3:
        total_support = sum(p.get('support_count', 0) for p in patterns)
        st.metric("Total Support", total_support)
    
    with col4:
        avg_success = sum(p.get('success_rate', 0) for p in patterns) / len(patterns)
        st.metric("Avg Success Rate", f"{avg_success:.0%}")

