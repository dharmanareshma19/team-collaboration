"""
NIDS Dashboard - Multi-page Application
Main entry point with navigation
"""

import streamlit as st
import os
import sys
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Page configuration
st.set_page_config(
    page_title="🛡️ NIDS Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/your-repo/nids',
        'Report a bug': 'https://github.com/your-repo/nids/issues',
        'About': '''
        ## Network Intrusion Detection System
        **Version:** 1.0.0
        **Built with:** Python, Scikit-learn, Streamlit
        **Real-time threat detection and analysis**
        '''
    }
)

# Custom CSS for modern design
st.markdown("""
<style>
    /* Background gradient */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        background-attachment: fixed;
        color: #ffffff;
    }

    /* Main container */
    .main {
        padding-top: 0rem;
        background: rgba(15, 12, 41, 0.95);
    }

    /* Header styling */
    .dashboard-header {
        text-align: center;
        padding: 30px 0;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.15) 0%, rgba(100, 200, 255, 0.05) 100%);
        border-radius: 20px;
        border: 2px solid rgba(0, 212, 255, 0.3);
        margin-bottom: 30px;
        box-shadow: 0 10px 40px rgba(0, 212, 255, 0.1);
    }

    .dashboard-title {
        font-size: 3.5em;
        margin: 0;
        text-shadow: 0 0 20px rgba(0, 212, 255, 0.6);
        background: linear-gradient(45deg, #00d4ff, #0099cc, #00d4ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 800;
        letter-spacing: 1px;
    }

    .dashboard-subtitle {
        font-size: 1.4em;
        color: #00d4ff;
        margin: 15px 0 0 0;
        text-shadow: 0 0 10px rgba(0, 212, 255, 0.4);
        font-weight: 500;
    }

    /* Navigation cards */
    .nav-card {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(100, 200, 255, 0.05) 100%);
        border: 2px solid rgba(0, 212, 255, 0.3);
        border-radius: 15px;
        padding: 25px;
        text-align: center;
        transition: all 0.3s ease;
        cursor: pointer;
        margin: 10px;
        box-shadow: 0 8px 32px rgba(0, 212, 255, 0.1);
        backdrop-filter: blur(4px);
    }

    .nav-card:hover {
        border: 2px solid #00d4ff;
        box-shadow: 0 12px 48px rgba(0, 212, 255, 0.25);
        transform: translateY(-5px);
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.2) 0%, rgba(100, 200, 255, 0.1) 100%);
    }

    .nav-icon {
        font-size: 3em;
        margin-bottom: 15px;
        display: block;
    }

    .nav-title {
        font-size: 1.3em;
        font-weight: 700;
        color: #00d4ff;
        margin-bottom: 8px;
        text-shadow: 0 0 10px rgba(0, 212, 255, 0.3);
    }

    .nav-description {
        color: #b3e5fc;
        font-size: 0.9em;
        line-height: 1.4;
    }

    /* Status indicators */
    .status-container {
        display: flex;
        justify-content: center;
        gap: 30px;
        margin: 20px 0;
        flex-wrap: wrap;
    }

    .status-item {
        background: rgba(48, 43, 99, 0.5);
        border-radius: 12px;
        padding: 15px 25px;
        border: 1px solid rgba(0, 212, 255, 0.2);
        text-align: center;
    }

    .status-label {
        color: #b3e5fc;
        font-size: 0.9em;
        margin-bottom: 5px;
    }

    .status-value {
        color: #00d4ff;
        font-size: 1.2em;
        font-weight: 700;
        text-shadow: 0 0 10px rgba(0, 212, 255, 0.3);
    }

    /* Footer */
    .footer {
        text-align: center;
        padding: 20px;
        margin-top: 50px;
        color: #666;
        border-top: 1px solid rgba(0, 212, 255, 0.1);
    }

    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.3) 0%, rgba(100, 200, 255, 0.1) 100%);
        border: 2px solid rgba(0, 212, 255, 0.5);
        color: #00d4ff;
        border-radius: 10px;
        font-weight: 600;
        padding: 12px 24px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 212, 255, 0.1);
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.5) 0%, rgba(100, 200, 255, 0.2) 100%);
        border: 2px solid #00d4ff;
        box-shadow: 0 6px 25px rgba(0, 212, 255, 0.25);
        transform: translateY(-2px);
    }

    /* Hide default streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .sidebar {visibility: hidden;}

    /* Back button styling */
    .back-button {
        position: fixed;
        top: 20px;
        left: 20px;
        z-index: 1000;
        background: linear-gradient(135deg, rgba(255, 77, 77, 0.3) 0%, rgba(255, 107, 107, 0.1) 100%);
        border: 2px solid rgba(255, 77, 77, 0.5);
        color: #ff9999;
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(255, 77, 77, 0.1);
    }

    .back-button:hover {
        background: linear-gradient(135deg, rgba(255, 77, 77, 0.5) 0%, rgba(255, 107, 107, 0.2) 100%);
        border: 2px solid #ff4d4d;
        box-shadow: 0 6px 25px rgba(255, 77, 77, 0.25);
        transform: translateY(-2px);
    }
</style>
""", unsafe_allow_html=True)

# Import page modules
from pages import overview, alerts, traffic, ip_analysis, settings

# Navigation state
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'home'

def navigate_to(page):
    """Navigate to a specific page"""
    st.session_state.current_page = page
    st.rerun()

def render_header():
    """Render the main dashboard header"""
    st.markdown("""
    <div class="dashboard-header">
        <h1 class="dashboard-title">🛡️ Network Intrusion Detection System</h1>
        <p class="dashboard-subtitle">Real-time Threat Detection & Analysis Platform</p>
    </div>
    """, unsafe_allow_html=True)

    # Status indicators
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="status-item">
            <div class="status-label">System Status</div>
            <div class="status-value">🟢 Online</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="status-item">
            <div class="status-label">Last Updated</div>
            <div class="status-value">{datetime.now().strftime('%H:%M:%S')}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="status-item">
            <div class="status-label">Version</div>
            <div class="status-value">1.0.0</div>
        </div>
        """, unsafe_allow_html=True)

def render_navigation():
    """Render navigation cards"""
    st.markdown("### 🧭 Navigation")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        if st.button("🏠 Overview", key="nav_overview", use_container_width=True):
            navigate_to('overview')
        st.markdown("""
        <div class="nav-card">
            <span class="nav-icon">📊</span>
            <div class="nav-title">Overview</div>
            <div class="nav-description">System metrics and key statistics</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        if st.button("🚨 Alerts", key="nav_alerts", use_container_width=True):
            navigate_to('alerts')
        st.markdown("""
        <div class="nav-card">
            <span class="nav-icon">🚨</span>
            <div class="nav-title">Alerts</div>
            <div class="nav-description">Real-time threat detection and alerts</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        if st.button("📊 Traffic", key="nav_traffic", use_container_width=True):
            navigate_to('traffic')
        st.markdown("""
        <div class="nav-card">
            <span class="nav-icon">📊</span>
            <div class="nav-title">Traffic</div>
            <div class="nav-description">Network traffic analysis and monitoring</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        if st.button("🔍 IP Analysis", key="nav_ip", use_container_width=True):
            navigate_to('ip_analysis')
        st.markdown("""
        <div class="nav-card">
            <span class="nav-icon">🔍</span>
            <div class="nav-title">IP Analysis</div>
            <div class="nav-description">IP reputation and threat analysis</div>
        </div>
        """, unsafe_allow_html=True)

    with col5:
        if st.button("⚙️ Settings", key="nav_settings", use_container_width=True):
            navigate_to('settings')
        st.markdown("""
        <div class="nav-card">
            <span class="nav-icon">⚙️</span>
            <div class="nav-title">Settings</div>
            <div class="nav-description">Configuration and system settings</div>
        </div>
        """, unsafe_allow_html=True)

def render_home():
    """Render the home page"""
    render_header()
    render_navigation()

    st.markdown("---")

    # Quick stats
    st.markdown("### 📈 Quick Statistics")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Alerts", "1,247", "↗️ 12%")
    with col2:
        st.metric("Packets Captured", "45.2K", "↗️ 8%")
    with col3:
        st.metric("Active IPs", "156", "↗️ 5%")
    with col4:
        st.metric("Critical Threats", "23", "↗️ 3%")

    st.markdown("---")

    # Recent activity
    st.markdown("### 🔔 Recent Activity")
    st.info("🟢 System initialized successfully")
    st.info("🟢 Traffic monitoring active")
    st.info("🟢 ML models loaded")
    st.info("🟢 API server running on port 5000")

def main():
    """Main application"""
    # Handle navigation
    if st.session_state.current_page == 'home':
        render_home()
    elif st.session_state.current_page == 'overview':
        overview.render_page()
    elif st.session_state.current_page == 'alerts':
        alerts.render_page()
    elif st.session_state.current_page == 'traffic':
        traffic.render_page()
    elif st.session_state.current_page == 'ip_analysis':
        ip_analysis.render_page()
    elif st.session_state.current_page == 'settings':
        settings.render_page()

    # Footer
    st.markdown("---")
    st.markdown("""
    <div class="footer">
        <p>🛡️ NIDS Dashboard v1.0.0 | Built with ❤️ using Streamlit</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
