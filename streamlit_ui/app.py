"""Main Streamlit application."""

import streamlit as st

from streamlit_ui.config import get_config
from streamlit_ui.views import home, pattern_learning, payment_processing, about
from streamlit_ui.styles import apply_custom_styles


def main():
    """Main application entry point."""
    
    # Apply custom styling
    apply_custom_styles()
    
    # Initialize session state
    if 'page' not in st.session_state:
        st.session_state.page = 'Home'
    
    # Sidebar navigation
    with st.sidebar:
        st.title("🛡️ Anomaly Detection")
        st.write("**AI-Powered Monitoring**")
        
        st.divider()
        
        # Navigation
        st.subheader("📑 Navigation")
        
        pages = ["Home", "Anomaly Detection", "Pattern Learning", "About"]
        
        for page in pages:
            if st.button(
                page,
                key=f"nav_{page}",
                use_container_width=True,
                type="primary" if st.session_state.page == page else "secondary"
            ):
                st.session_state.page = page
                st.rerun()
        
        st.divider()
        
        # Quick info
        config = get_config()
        st.caption(f"**API:** {config.api_url}")
        st.caption(f"**Model:** {config.model_name}")
        
        st.divider()
        
        # Documentation links
        st.subheader("📚 Documentation")
        st.markdown("""
        - Full demo guide
        - Project documentation
        - Graph database schema
        """)
        
        st.divider()
        
        # Clear session button
        if st.button("🔄 Clear Session", use_container_width=True):
            # Clear all session state except page
            current_page = st.session_state.page
            st.session_state.clear()
            st.session_state.page = current_page
            st.rerun()
    
    # Render selected page
    if st.session_state.page == 'Home':
        home.render()
    elif st.session_state.page == 'Pattern Learning':
        pattern_learning.render()
    elif st.session_state.page == 'Anomaly Detection':
        payment_processing.render()
    elif st.session_state.page == 'About':
        about.render()
    
    # Footer
    st.divider()
    st.caption("AI-Powered Payment Anomaly Detection - Configuration from config.yaml")


if __name__ == "__main__":
    main()
