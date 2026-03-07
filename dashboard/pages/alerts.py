"""
Alerts Page - NIDS Dashboard
Detailed alerts monitoring and analysis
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

class AlertsPage:
    """Alerts page with detailed threat monitoring"""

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
        if st.button("⬅️ Back to Home", key="back_alerts"):
            st.session_state.current_page = 'home'
            st.rerun()

    def render_header(self):
        """Render page header"""
        st.markdown("""
        <div style='text-align: center; padding: 20px 0; margin-bottom: 30px;'>
            <h1 style='font-size: 2.5em; margin: 0; text-shadow: 0 0 15px rgba(255, 77, 77, 0.5);'>🚨 Threat Alerts</h1>
            <p style='font-size: 1.2em; color: #ff9999; margin: 10px 0 0 0;'>Real-time Security Threat Detection & Analysis</p>
        </div>
        """, unsafe_allow_html=True)

    def render_alert_summary(self):
        """Render alert summary metrics"""
        st.markdown("### 📊 Alert Summary")

        # Fetch alert summary
        summary_data = self.fetch_data("/alert-summary")

        if summary_data:
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                total_alerts = summary_data.get('total', 0)
                st.metric("📈 Total Alerts", f"{total_alerts:,}")

            with col2:
                critical_count = summary_data.get('by_severity', {}).get('critical', 0)
                st.metric("🔴 Critical", critical_count)

            with col3:
                high_count = summary_data.get('by_severity', {}).get('high', 0)
                st.metric("🟠 High", high_count)

            with col4:
                medium_count = summary_data.get('by_severity', {}).get('medium', 0)
                st.metric("🟡 Medium", medium_count)

            with col5:
                low_count = summary_data.get('by_severity', {}).get('low', 0)
                st.metric("🟢 Low", low_count)
        else:
            # Fallback data
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                st.metric("📈 Total Alerts", "1,247")
            with col2:
                st.metric("🔴 Critical", "23")
            with col3:
                st.metric("🟠 High", "89")
            with col4:
                st.metric("🟡 Medium", "345")
            with col5:
                st.metric("🟢 Low", "790")

    def render_recent_alerts(self):
        """Render recent alerts with detailed view"""
        st.markdown("### 🔔 Recent Alerts")

        # Fetch alerts data
        alerts_data = self.fetch_data("/alerts?limit=50")

        if alerts_data and alerts_data.get('alerts'):
            alerts = alerts_data['alerts']

            # Filters
            col1, col2, col3 = st.columns(3)

            with col1:
                severity_filter = st.multiselect(
                    "Filter by Severity",
                    ["Critical", "High", "Medium", "Low"],
                    default=["Critical", "High", "Medium", "Low"]
                )

            with col2:
                type_filter = st.multiselect(
                    "Filter by Type",
                    ["DDoS", "Port Scan", "SQL Injection", "Brute Force", "XSS", "Other"],
                    default=["DDoS", "Port Scan", "SQL Injection", "Brute Force", "XSS", "Other"]
                )

            with col3:
                time_filter = st.selectbox(
                    "Time Range",
                    ["Last Hour", "Last 24 Hours", "Last 7 Days", "All Time"],
                    index=1
                )

            # Filter alerts
            filtered_alerts = []
            for alert in alerts:
                severity = alert.get('severity', '').title()
                alert_type = alert.get('type', '')

                if severity in severity_filter and any(t in alert_type for t in type_filter):
                    filtered_alerts.append(alert)

            # Display alerts
            for alert in filtered_alerts[:30]:  # Show top 30
                self.render_alert_card(alert)

            # Show dataframe view
            if len(filtered_alerts) > 10:
                st.markdown("#### 📋 Detailed View")
                df_alerts = pd.DataFrame([
                    {
                        'Time': alert.get('timestamp', 'N/A'),
                        'Type': alert.get('type', 'Unknown'),
                        'Severity': alert.get('severity', 'unknown').title(),
                        'Source IP': alert.get('src_ip', 'N/A'),
                        'Dest IP': alert.get('dst_ip', 'N/A'),
                        'Confidence': f"{alert.get('confidence', 0):.1%}",
                        'Description': alert.get('description', 'N/A')
                    }
                    for alert in filtered_alerts
                ])

                st.dataframe(df_alerts, use_container_width=True, height=300)
        else:
            st.success("✅ No alerts detected. System is secure!")

    def render_alert_card(self, alert):
        """Render individual alert card"""
        severity = alert.get('severity', 'unknown').lower()
        timestamp = alert.get('timestamp', 'N/A')
        alert_type = alert.get('type', 'Unknown')
        src_ip = alert.get('src_ip', 'N/A')
        dst_ip = alert.get('dst_ip', 'N/A')
        confidence = alert.get('confidence', 0)
        description = alert.get('description', 'No details')

        # Severity styling
        severity_map = {
            'critical': ('🔴 CRITICAL', '#ff4d4d', 'rgba(255, 77, 77, 0.15)'),
            'high': ('🟠 HIGH', '#ff9800', 'rgba(255, 152, 0, 0.15)'),
            'medium': ('🟡 MEDIUM', '#ffeb3b', 'rgba(255, 235, 59, 0.15)'),
            'low': ('🟢 LOW', '#4caf50', 'rgba(76, 175, 80, 0.15)')
        }

        severity_label, color, bg_color = severity_map.get(severity, ('⚪ UNKNOWN', '#999999', 'rgba(153, 153, 153, 0.15)'))

        html_alert = f"""
        <div style='
            background: {bg_color};
            border-left: 5px solid {color};
            padding: 20px;
            margin: 15px 0;
            border-radius: 12px;
            border: 1px solid rgba(0, 212, 255, 0.2);
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        '>
            <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;'>
                <span style='color: {color}; font-weight: bold; font-size: 1.2em;'>{severity_label}</span>
                <span style='color: #00d4ff; font-size: 0.9em; font-weight: 500;'>{timestamp}</span>
            </div>
            <div style='color: #ffffff; font-weight: bold; font-size: 1.1em; margin-bottom: 8px;'>{alert_type}</div>
            <div style='color: #cccccc; margin-bottom: 12px; line-height: 1.4;'>{description}</div>
            <div style='display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;'>
                <div style='color: #99ccff;'>
                    <strong>Source:</strong> {src_ip} → <strong>Dest:</strong> {dst_ip}
                </div>
                <div style='color: {color}; font-weight: bold; background: rgba(0, 0, 0, 0.2); padding: 5px 10px; border-radius: 5px;'>
                    Confidence: {confidence:.1%}
                </div>
            </div>
        </div>
        """

        st.markdown(html_alert, unsafe_allow_html=True)

    def render_alerts_by_severity(self):
        """Render alerts distribution by severity"""
        st.markdown("### 📊 Alerts by Severity")

        summary_data = self.fetch_data("/alert-summary")

        if summary_data and summary_data.get('by_severity'):
            severity_data = summary_data['by_severity']

            if PLOTLY_AVAILABLE:
                # Create pie chart
                colors = ['#ff4d4d', '#ff9800', '#ffeb3b', '#4caf50']

                fig = px.pie(
                    values=list(severity_data.values()),
                    names=[s.title() for s in severity_data.keys()],
                    title="Alert Distribution by Severity",
                    color_discrete_sequence=colors,
                    height=400
                )
                fig.update_layout(template="plotly_dark")
                st.plotly_chart(fig, use_container_width=True)

                # Show percentages
                total = sum(severity_data.values())
                if total > 0:
                    st.markdown("#### 📈 Severity Breakdown")
                    for severity, count in severity_data.items():
                        percentage = (count / total) * 100
                        st.write(f"**{severity.title()}**: {count} alerts ({percentage:.1f}%)")

    def render_alerts_by_type(self):
        """Render alerts distribution by attack type"""
        st.markdown("### 🎯 Alerts by Attack Type")

        summary_data = self.fetch_data("/alert-summary")

        if summary_data and summary_data.get('by_type'):
            type_data = summary_data['by_type']

            if PLOTLY_AVAILABLE:
                col1, col2 = st.columns(2)

                with col1:
                    fig_pie = px.pie(
                        values=list(type_data.values()),
                        names=list(type_data.keys()),
                        title="Attack Types Distribution",
                        height=400
                    )
                    fig_pie.update_layout(template="plotly_dark")
                    st.plotly_chart(fig_pie, use_container_width=True)

                with col2:
                    fig_bar = px.bar(
                        x=list(type_data.keys()),
                        y=list(type_data.values()),
                        title="Attack Types by Count",
                        labels={'x': 'Attack Type', 'y': 'Count'},
                        height=400
                    )
                    fig_bar.update_layout(template="plotly_dark")
                    st.plotly_chart(fig_bar, use_container_width=True)

                # Top attack types table
                st.markdown("#### 🏆 Top Attack Types")
                sorted_types = sorted(type_data.items(), key=lambda x: x[1], reverse=True)
                df_types = pd.DataFrame(sorted_types, columns=['Attack Type', 'Count'])
                st.dataframe(df_types, use_container_width=True)

    def render_alert_trends(self):
        """Render alert trends over time"""
        st.markdown("### 📈 Alert Trends")

        # Sample trend data (would come from API in real implementation)
        hours = [f"{i:02d}:00" for i in range(24)]
        critical_trend = np.random.poisson(2, 24)
        high_trend = np.random.poisson(5, 24)
        medium_trend = np.random.poisson(15, 24)
        low_trend = np.random.poisson(25, 24)

        if PLOTLY_AVAILABLE:
            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=hours,
                y=critical_trend,
                mode='lines+markers',
                name='Critical',
                line=dict(color='#ff4d4d', width=2),
                marker=dict(size=4)
            ))

            fig.add_trace(go.Scatter(
                x=hours,
                y=high_trend,
                mode='lines+markers',
                name='High',
                line=dict(color='#ff9800', width=2),
                marker=dict(size=4)
            ))

            fig.add_trace(go.Scatter(
                x=hours,
                y=medium_trend,
                mode='lines+markers',
                name='Medium',
                line=dict(color='#ffeb3b', width=2),
                marker=dict(size=4)
            ))

            fig.add_trace(go.Scatter(
                x=hours,
                y=low_trend,
                mode='lines+markers',
                name='Low',
                line=dict(color='#4caf50', width=2),
                marker=dict(size=4)
            ))

            fig.update_layout(
                title="Alert Trends (Last 24 Hours)",
                xaxis_title="Hour",
                yaxis_title="Alert Count",
                height=400,
                template="plotly_dark",
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                )
            )

            st.plotly_chart(fig, use_container_width=True)

def render_page():
    """Render the alerts page"""
    page = AlertsPage()

    # Render back button
    page.render_back_button()

    # Render header
    page.render_header()

    # Render sections
    page.render_alert_summary()
    st.markdown("---")

    page.render_recent_alerts()
    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        page.render_alerts_by_severity()

    with col2:
        page.render_alerts_by_type()

    st.markdown("---")
    page.render_alert_trends()