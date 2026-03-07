"""
Overview Page - NIDS Dashboard
System metrics and key statistics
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

class OverviewPage:
    """Overview page with system metrics and statistics"""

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
        if st.button("⬅️ Back to Home", key="back_overview"):
            st.session_state.current_page = 'home'
            st.rerun()

    def render_header(self):
        """Render page header"""
        st.markdown("""
        <div style='text-align: center; padding: 20px 0; margin-bottom: 30px;'>
            <h1 style='font-size: 2.5em; margin: 0; text-shadow: 0 0 15px rgba(0, 212, 255, 0.5);'>📊 System Overview</h1>
            <p style='font-size: 1.2em; color: #00d4ff; margin: 10px 0 0 0;'>Real-time NIDS Performance Metrics</p>
        </div>
        """, unsafe_allow_html=True)

    def render_system_status(self):
        """Render system status indicators"""
        st.markdown("### 🔄 System Status")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("🖥️ CPU Usage", "23%", "↗️ 2%")
        with col2:
            st.metric("🧠 Memory", "1.2GB", "↘️ 0.1GB")
        with col3:
            st.metric("💾 Disk Usage", "45%", "↗️ 1%")
        with col4:
            st.metric("🌐 Network I/O", "2.1MB/s", "↗️ 0.3MB/s")

    def render_key_metrics(self):
        """Render key performance metrics"""
        st.markdown("### 📈 Key Metrics")

        # Fetch dashboard data
        dashboard_data = self.fetch_data("/dashboard-data")

        if dashboard_data:
            alerts = dashboard_data.get('alerts', {})
            traffic = dashboard_data.get('traffic', {})

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                total_alerts = alerts.get('total', 0)
                st.metric(
                    "🚨 Total Alerts",
                    f"{total_alerts:,}",
                    delta="↗️ 12",
                    help="Total alerts detected"
                )

            with col2:
                total_packets = traffic.get('total_packets', 0)
                st.metric(
                    "📦 Packets Processed",
                    f"{total_packets:,}",
                    delta="↗️ 1,234",
                    help="Total packets captured and analyzed"
                )

            with col3:
                total_ips = traffic.get('total_ips', 0)
                st.metric(
                    "🌐 IPs Monitored",
                    f"{total_ips:,}",
                    delta="↗️ 5",
                    help="Unique IP addresses being monitored"
                )

            with col4:
                critical_alerts = len([a for a in alerts.get('recent', []) if a.get('severity') == 'critical'])
                st.metric(
                    "🔴 Critical Threats",
                    critical_alerts,
                    delta="↘️ 2",
                    help="Critical severity alerts"
                )
        else:
            # Fallback with sample data
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("🚨 Total Alerts", "1,247", "↗️ 12")
            with col2:
                st.metric("📦 Packets Processed", "45.2K", "↗️ 1,234")
            with col3:
                st.metric("🌐 IPs Monitored", "156", "↗️ 5")
            with col4:
                st.metric("🔴 Critical Threats", "23", "↘️ 2")

    def render_alerts_overview(self):
        """Render alerts overview chart"""
        st.markdown("### 🚨 Alerts Overview")

        # Fetch alert summary
        summary_data = self.fetch_data("/alert-summary")

        if summary_data and summary_data.get('by_severity'):
            severity_data = summary_data['by_severity']

            # Create columns for metrics
            col1, col2, col3, col4 = st.columns(4)

            severity_colors = {
                'critical': '#ff4d4d',
                'high': '#ff9800',
                'medium': '#ffeb3b',
                'low': '#4caf50'
            }

            severity_emojis = {
                'critical': '🔴',
                'high': '🟠',
                'medium': '🟡',
                'low': '🟢'
            }

            for i, (severity, count) in enumerate(severity_data.items()):
                with [col1, col2, col3, col4][i]:
                    emoji = severity_emojis.get(severity.lower(), '⚪')
                    st.metric(f"{emoji} {severity.title()}", count)

            # Create visualization
            if PLOTLY_AVAILABLE:
                fig = go.Figure(data=[
                    go.Bar(
                        x=list(severity_data.keys()),
                        y=list(severity_data.values()),
                        marker_color=[severity_colors.get(s.lower(), '#999999') for s in severity_data.keys()],
                        text=list(severity_data.values()),
                        textposition='outside'
                    )
                ])

                fig.update_layout(
                    title="Alert Distribution by Severity",
                    xaxis_title="Severity",
                    yaxis_title="Count",
                    height=400,
                    template="plotly_dark",
                    showlegend=False
                )

                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("📊 No alert data available yet")

    def render_traffic_overview(self):
        """Render traffic overview"""
        st.markdown("### 📊 Traffic Overview")

        # Fetch traffic summary
        traffic_data = self.fetch_data("/traffic/summary")

        if traffic_data:
            col1, col2, col3 = st.columns(3)

            with col1:
                total_packets = traffic_data.get('total_packets', 0)
                st.metric("Total Packets", f"{total_packets:,}")

            with col2:
                active_flows = traffic_data.get('active_flows', 0)
                st.metric("Active Flows", active_flows)

            with col3:
                bytes_processed = traffic_data.get('bytes_processed', 0)
                st.metric("Data Processed", f"{bytes_processed / (1024*1024):.1f} MB")
        else:
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Packets", "45,231")
            with col2:
                st.metric("Active Flows", "127")
            with col3:
                st.metric("Data Processed", "2.1 MB")

    def render_recent_activity(self):
        """Render recent activity feed"""
        st.markdown("### 🔔 Recent Activity")

        # Sample recent activities
        activities = [
            {"time": "14:32:15", "type": "alert", "message": "🚨 DDoS attack detected from 192.168.1.100", "severity": "high"},
            {"time": "14:31:42", "type": "traffic", "message": "📦 Large data transfer detected (2.5MB)", "severity": "medium"},
            {"time": "14:30:18", "type": "system", "message": "🟢 ML model retrained successfully", "severity": "info"},
            {"time": "14:28:55", "type": "alert", "message": "⚠️ Port scan detected from 10.0.0.15", "severity": "medium"},
            {"time": "14:27:33", "type": "traffic", "message": "🌐 New IP address detected: 203.0.113.1", "severity": "low"},
        ]

        for activity in activities:
            severity_colors = {
                'high': '#ff9800',
                'medium': '#ffeb3b',
                'low': '#4caf50',
                'info': '#00d4ff'
            }

            color = severity_colors.get(activity['severity'], '#999999')

            st.markdown(f"""
            <div style='
                background: rgba(48, 43, 99, 0.3);
                border-left: 3px solid {color};
                padding: 10px 15px;
                margin: 5px 0;
                border-radius: 5px;
                font-size: 0.9em;
            '>
                <span style='color: #b3e5fc; font-weight: bold;'>{activity['time']}</span>
                <span style='color: #ffffff; margin-left: 10px;'>{activity['message']}</span>
            </div>
            """, unsafe_allow_html=True)

    def render_performance_charts(self):
        """Render performance charts"""
        st.markdown("### 📈 Performance Trends")

        # Sample performance data
        hours = [f"{i}:00" for i in range(24)]
        alerts_per_hour = np.random.poisson(5, 24)
        packets_per_hour = np.random.poisson(1000, 24)

        if PLOTLY_AVAILABLE:
            col1, col2 = st.columns(2)

            with col1:
                fig1 = go.Figure()
                fig1.add_trace(go.Scatter(
                    x=hours,
                    y=alerts_per_hour,
                    mode='lines+markers',
                    name='Alerts',
                    line=dict(color='#ff4d4d', width=2),
                    marker=dict(size=6)
                ))
                fig1.update_layout(
                    title="Alerts per Hour (Last 24h)",
                    xaxis_title="Hour",
                    yaxis_title="Alert Count",
                    height=300,
                    template="plotly_dark"
                )
                st.plotly_chart(fig1, use_container_width=True)

            with col2:
                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(
                    x=hours,
                    y=packets_per_hour,
                    mode='lines+markers',
                    name='Packets',
                    line=dict(color='#00d4ff', width=2),
                    marker=dict(size=6)
                ))
                fig2.update_layout(
                    title="Packets per Hour (Last 24h)",
                    xaxis_title="Hour",
                    yaxis_title="Packet Count",
                    height=300,
                    template="plotly_dark"
                )
                st.plotly_chart(fig2, use_container_width=True)

def render_page():
    """Render the overview page"""
    page = OverviewPage()

    # Render back button
    page.render_back_button()

    # Render header
    page.render_header()

    # Render sections
    page.render_system_status()
    st.markdown("---")

    page.render_key_metrics()
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        page.render_alerts_overview()

    with col2:
        page.render_traffic_overview()

    st.markdown("---")
    page.render_recent_activity()
    st.markdown("---")
    page.render_performance_charts()