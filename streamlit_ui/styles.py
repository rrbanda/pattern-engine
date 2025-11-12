"""Custom CSS styles for enhanced UI."""

import streamlit as st


def apply_custom_styles():
    """Apply custom CSS styling to enhance the UI."""
    
    st.markdown("""
    <style>
    /* Main container styling with better spacing */
    .main {
        padding: 1rem 2rem 2rem 2rem;
        max-width: 1400px;
        margin: 0 auto;
    }
    
    /* Prevent content overlap */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 2rem;
    }
    
    /* Metric cards with gradient */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: bold;
        background: linear-gradient(90deg, #FF6B6B 0%, #FF8E53 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Better spacing between elements */
    .element-container {
        margin-bottom: 1rem;
    }
    
    /* Success/Error boxes with better styling */
    .stAlert {
        border-radius: 10px;
        padding: 1rem;
        border-left: 4px solid;
    }
    
    /* Info boxes */
    .stAlert[data-baseweb="notification"] {
        background-color: rgba(30, 37, 48, 0.8);
        backdrop-filter: blur(10px);
    }
    
    /* Buttons with hover effect and better spacing */
    .stButton {
        margin: 0.5rem 0;
    }
    
    .stButton > button {
        border-radius: 10px;
        border: none;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.15);
        height: 3rem;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(255, 107, 107, 0.4);
    }
    
    /* Primary button special styling */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%) !important;
        color: white !important;
    }
    
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #FF8E53 0%, #FF6B6B 100%) !important;
    }
    
    /* Expandable sections */
    .streamlit-expanderHeader {
        background-color: rgba(30, 37, 48, 0.5);
        border-radius: 8px;
        padding: 0.5rem;
        font-weight: 600;
    }
    
    /* Cards/containers */
    [data-testid="stExpander"] {
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        background: rgba(30, 37, 48, 0.3);
        backdrop-filter: blur(10px);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1E2530 0%, #0E1117 100%);
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, #FF6B6B 0%, #FF8E53 100%);
        border-radius: 10px;
    }
    
    /* Headers with gradient underline and better spacing */
    h1, h2, h3 {
        position: relative;
        padding-bottom: 0.5rem;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    
    h1 {
        font-size: 2.5rem;
        font-weight: 700;
    }
    
    h2 {
        font-size: 2rem;
        font-weight: 600;
    }
    
    h3 {
        font-size: 1.5rem;
        font-weight: 600;
    }
    
    h1::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 0;
        width: 100px;
        height: 4px;
        background: linear-gradient(90deg, #FF6B6B 0%, #FF8E53 100%);
        border-radius: 2px;
    }
    
    /* Input fields */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > div {
        border-radius: 8px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        background-color: rgba(30, 37, 48, 0.5);
    }
    
    /* Divider with gradient and proper spacing */
    hr {
        margin: 2.5rem 0;
        border: none;
        height: 2px;
        background: linear-gradient(90deg, 
            transparent 0%, 
            rgba(255, 107, 107, 0.5) 50%, 
            transparent 100%
        );
    }
    
    /* Card-like containers */
    .stMarkdown > div > p {
        line-height: 1.6;
    }
    
    /* Better column spacing */
    [data-testid="column"] {
        padding: 0 0.5rem;
    }
    
    /* Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 10px 20px;
        background-color: rgba(30, 37, 48, 0.5);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%);
    }
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #1E2530;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #FF6B6B 0%, #FF8E53 100%);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #FF6B6B;
    }
    
    /* Animation for loading */
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    .stSpinner > div {
        border-color: #FF6B6B !important;
    }
    </style>
    """, unsafe_allow_html=True)


def get_theme_colors():
    """Return theme colors for use in charts/visualizations."""
    return {
        'primary': '#FF6B6B',
        'secondary': '#FF8E53',
        'success': '#00C853',
        'warning': '#FFA726',
        'error': '#F44336',
        'info': '#29B6F6',
        'background': '#0E1117',
        'surface': '#1E2530',
        'text': '#FAFAFA'
    }

