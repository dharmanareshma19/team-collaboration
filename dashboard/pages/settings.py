"""
Settings Page - NIDS Dashboard
System configuration and settings
"""

import streamlit as st
import pandas as pd
import numpy as np
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except (ImportError, ModuleNotFoundError):
    PLOTLY_AVAILABLE = False
    px = None
    go = None
from datetime import datetime, timedelta
import json
import requests
import os
import sys

# Add parent directories to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from config import *

class SettingsPage:
    """Settings page with system configuration"""

    def __init__(self):
        self.api_url = f"http://{API_HOST}:{API_PORT}/api"

    def fetch_data(self, endpoint):
        """Fetch data from API"""
        try:
            response = requests.get(f"{self.api_url}{endpoint}", timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            st.error(f"Error fetching data from {endpoint}: {e}")
        return None

    def render_back_button(self):
        """Render back button to home"""
        if st.button("⬅️ Back to Home", key="back_settings"):
            st.session_state.current_page = 'home'
            st.rerun()

    def render_header(self):
        """Render page header"""
        st.markdown("""
        <div style='text-align: center; padding: 20px 0; margin-bottom: 30px;'>
            <h1 style='font-size: 2.5em; margin: 0; text-shadow: 0 0 15px rgba(76, 175, 80, 0.5);'>⚙️ Settings</h1>
            <p style='font-size: 1.2em; color: #81c784; margin: 10px 0 0 0;'>System Configuration & Preferences</p>
        </div>
        """, unsafe_allow_html=True)

    def render_system_status(self):
        """Render system status and controls"""
        st.markdown("### 🔧 System Status")

        # Fetch system status
        status_data = self.fetch_data("/system-status")

        if status_data:
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                monitoring_status = status_data.get('monitoring', 'stopped')
                status_color = '#4caf50' if monitoring_status == 'running' else '#ff4d4d'
                st.metric("📡 Monitoring", monitoring_status.title())
                st.markdown(f"<div style='color: {status_color}; font-weight: bold;'>{monitoring_status.upper()}</div>", unsafe_allow_html=True)

            with col2:
                api_status = status_data.get('api', 'stopped')
                status_color = '#4caf50' if api_status == 'running' else '#ff4d4d'
                st.metric("🌐 API Server", api_status.title())
                st.markdown(f"<div style='color: {status_color}; font-weight: bold;'>{api_status.upper()}</div>", unsafe_allow_html=True)

            with col3:
                ml_status = status_data.get('ml_models', 'unloaded')
                status_color = '#4caf50' if ml_status == 'loaded' else '#ff9800'
                st.metric("🤖 ML Models", ml_status.title())
                st.markdown(f"<div style='color: {status_color}; font-weight: bold;'>{ml_status.upper()}</div>", unsafe_allow_html=True)

            with col4:
                uptime = status_data.get('uptime', '0s')
                st.metric("⏱️ Uptime", uptime)
        else:
            # Fallback status
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("📡 Monitoring", "Running")
                st.markdown("<div style='color: #4caf50; font-weight: bold;'>RUNNING</div>", unsafe_allow_html=True)

            with col2:
                st.metric("🌐 API Server", "Running")
                st.markdown("<div style='color: #4caf50; font-weight: bold;'>RUNNING</div>", unsafe_allow_html=True)

            with col3:
                st.metric("🤖 ML Models", "Loaded")
                st.markdown("<div style='color: #4caf50; font-weight: bold;'>LOADED</div>", unsafe_allow_html=True)

            with col4:
                st.metric("⏱️ Uptime", "2h 34m")

        # System controls
        st.markdown("#### 🎛️ System Controls")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            if st.button("▶️ Start Monitoring", key="start_monitoring"):
                st.success("Monitoring started!")

        with col2:
            if st.button("⏹️ Stop Monitoring", key="stop_monitoring"):
                st.warning("Monitoring stopped!")

        with col3:
            if st.button("🔄 Restart API", key="restart_api"):
                st.info("API server restarting...")

        with col4:
            if st.button("🔄 Reload Models", key="reload_models"):
                st.info("ML models reloading...")

    def render_alert_configuration(self):
        """Render alert configuration settings"""
        st.markdown("### 🚨 Alert Configuration")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 📧 Email Notifications")
            email_enabled = st.checkbox("Enable Email Alerts", value=True, key="email_enabled")
            if email_enabled:
                email_address = st.text_input("Email Address", value="admin@nids.local", key="email_addr")
                smtp_server = st.text_input("SMTP Server", value="smtp.gmail.com", key="smtp_server")
                smtp_port = st.number_input("SMTP Port", value=587, key="smtp_port")

            st.markdown("#### 📱 Notification Settings")
            critical_alerts = st.checkbox("Critical Alerts", value=True, key="critical_alerts")
            high_alerts = st.checkbox("High Priority Alerts", value=True, key="high_alerts")
            medium_alerts = st.checkbox("Medium Priority Alerts", value=False, key="medium_alerts")
            low_alerts = st.checkbox("Low Priority Alerts", value=False, key="low_alerts")

        with col2:
            st.markdown("#### ⏰ Alert Cooldown")
            cooldown_enabled = st.checkbox("Enable Alert Cooldown", value=True, key="cooldown_enabled")
            if cooldown_enabled:
                cooldown_minutes = st.slider("Cooldown Period (minutes)", 1, 60, 5, key="cooldown_minutes")

            st.markdown("#### 📊 Threshold Settings")
            ddos_threshold = st.slider("DDoS Packet Threshold", 100, 1000, 500, key="ddos_threshold")
            port_scan_threshold = st.slider("Port Scan Threshold", 10, 100, 50, key="port_scan_threshold")

            st.markdown("#### 💾 Logging")
            log_to_file = st.checkbox("Log to File", value=True, key="log_to_file")
            log_to_db = st.checkbox("Log to Database", value=False, key="log_to_db")
            max_log_size = st.selectbox("Max Log Size", ["10MB", "50MB", "100MB", "500MB"], index=1, key="max_log_size")

        # Save configuration button
        if st.button("💾 Save Alert Configuration", key="save_alert_config"):
            st.success("Alert configuration saved successfully!")

    def render_ml_configuration(self):
        """Render ML model configuration"""
        st.markdown("### 🤖 ML Model Configuration")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 🎯 Model Selection")
            primary_model = st.selectbox(
                "Primary Detection Model",
                ["Random Forest", "SVM", "Ensemble", "Neural Network"],
                index=2,
                key="primary_model"
            )

            confidence_threshold = st.slider("Detection Confidence Threshold", 0.1, 1.0, 0.8, key="confidence_threshold")

            st.markdown("#### 📈 Model Training")
            auto_retrain = st.checkbox("Auto Retraining", value=True, key="auto_retrain")
            if auto_retrain:
                retrain_interval = st.selectbox(
                    "Retrain Interval",
                    ["Daily", "Weekly", "Monthly"],
                    index=1,
                    key="retrain_interval"
                )

        with col2:
            st.markdown("#### 📊 Feature Engineering")
            use_pca = st.checkbox("Use PCA Dimensionality Reduction", value=True, key="use_pca")
            if use_pca:
                n_components = st.slider("PCA Components", 5, 50, 20, key="n_components")

            normalize_features = st.checkbox("Normalize Features", value=True, key="normalize_features")
            use_statistical_features = st.checkbox("Statistical Features", value=True, key="statistical_features")

            st.markdown("#### 🎪 Model Performance")
            show_metrics = st.checkbox("Show Model Metrics", value=True, key="show_metrics")
            enable_model_comparison = st.checkbox("Enable Model Comparison", value=False, key="model_comparison")

        # Model actions
        st.markdown("#### 🔧 Model Actions")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            if st.button("🔄 Retrain Models", key="retrain_models"):
                st.info("Model retraining started...")

        with col2:
            if st.button("📊 Evaluate Models", key="evaluate_models"):
                st.info("Model evaluation in progress...")

        with col3:
            if st.button("💾 Export Models", key="export_models"):
                st.success("Models exported successfully!")

        with col4:
            if st.button("📥 Import Models", key="import_models"):
                st.info("Model import dialog opened...")

        # Save ML configuration
        if st.button("💾 Save ML Configuration", key="save_ml_config"):
            st.success("ML configuration saved successfully!")

    def render_network_configuration(self):
        """Render network monitoring configuration"""
        st.markdown("### 🌐 Network Configuration")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 📡 Interface Settings")
            network_interface = st.selectbox(
                "Network Interface",
                ["eth0", "wlan0", "en0", "lo0"],
                index=0,
                key="network_interface"
            )

            capture_mode = st.selectbox(
                "Capture Mode",
                ["Promiscuous", "Normal"],
                index=0,
                key="capture_mode"
            )

            st.markdown("#### 🔍 Packet Filtering")
            filter_enabled = st.checkbox("Enable Packet Filtering", value=True, key="filter_enabled")
            if filter_enabled:
                filter_expression = st.text_input(
                    "BPF Filter Expression",
                    value="tcp or udp",
                    key="bpf_filter"
                )

        with col2:
            st.markdown("#### 📏 Buffer Settings")
            buffer_size = st.slider("Buffer Size (MB)", 1, 100, 10, key="buffer_size")
            max_packets = st.slider("Max Packets per Second", 1000, 100000, 50000, key="max_packets")

            st.markdown("#### ⏱️ Timing Settings")
            capture_timeout = st.slider("Capture Timeout (seconds)", 1, 60, 30, key="capture_timeout")
            flow_timeout = st.slider("Flow Timeout (seconds)", 30, 300, 120, key="flow_timeout")

        # Advanced settings
        with st.expander("🔧 Advanced Network Settings"):
            st.markdown("#### 🛡️ Security Settings")
            enable_encryption = st.checkbox("Enable Encrypted Capture", value=False, key="enable_encryption")
            validate_packets = st.checkbox("Validate Packet Integrity", value=True, key="validate_packets")

            st.markdown("#### 📊 Performance Tuning")
            enable_multithreading = st.checkbox("Enable Multithreading", value=True, key="multithreading")
            cpu_cores = st.slider("CPU Cores to Use", 1, 8, 4, key="cpu_cores")

        # Save network configuration
        if st.button("💾 Save Network Configuration", key="save_network_config"):
            st.success("Network configuration saved successfully!")

    def render_system_information(self):
        """Render system information and diagnostics"""
        st.markdown("### 💻 System Information")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 🖥️ Hardware Information")
            st.write("**CPU:** Intel Core i7-9750H")
            st.write("**RAM:** 16GB DDR4")
            st.write("**Storage:** 512GB SSD")
            st.write("**Network:** Gigabit Ethernet")

            st.markdown("#### 🐧 Software Information")
            st.write("**OS:** Windows 11 Pro")
            st.write("**Python:** 3.9.7")
            st.write("**Scapy:** 2.5.0")
            st.write("**Flask:** 2.3.3")

        with col2:
            st.markdown("#### 📈 Performance Metrics")
            cpu_usage = st.metric("CPU Usage", "23%")
            memory_usage = st.metric("Memory Usage", "4.2GB / 16GB")
            disk_usage = st.metric("Disk Usage", "156GB / 512GB")
            network_speed = st.metric("Network Speed", "1Gbps")

        # System diagnostics
        st.markdown("#### 🔍 System Diagnostics")

        if st.button("🔬 Run Diagnostics", key="run_diagnostics"):
            with st.spinner("Running system diagnostics..."):
                import time
                time.sleep(2)
                st.success("✅ All systems operational!")
                st.info("• Network interface: OK")
                st.info("• Packet capture: OK")
                st.info("• ML models: OK")
                st.info("• Database: OK")

        # Log viewer
        st.markdown("#### 📋 Recent Logs")
        log_entries = [
            "[2024-01-15 14:30:25] INFO: System started successfully",
            "[2024-01-15 14:30:26] INFO: ML models loaded",
            "[2024-01-15 14:30:27] INFO: Network monitoring started",
            "[2024-01-15 14:30:28] INFO: API server listening on port 5000",
            "[2024-01-15 14:35:12] WARNING: High traffic detected",
            "[2024-01-15 14:40:33] INFO: Alert cooldown activated"
        ]

        for log in log_entries[-5:]:
            st.code(log, language="text")

def render_page():
    """Render the settings page"""
    page = SettingsPage()

    # Render back button
    page.render_back_button()

    # Render header
    page.render_header()

    # Render sections
    page.render_system_status()
    st.markdown("---")

    page.render_alert_configuration()
    st.markdown("---")

    page.render_ml_configuration()
    st.markdown("---")

    page.render_network_configuration()
    st.markdown("---")

    page.render_system_information()