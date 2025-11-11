"""
Pattern Engine - Streamlit 

A modular, interactive demo interface for the Pattern Engine.
All configuration loaded from config.yaml.
"""

import streamlit as st
from streamlit_ui.app import main

if __name__ == "__main__":
    # Set page config
    st.set_page_config(
        page_title="AI Payment Anomaly Detection",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Run the main app
    main()

