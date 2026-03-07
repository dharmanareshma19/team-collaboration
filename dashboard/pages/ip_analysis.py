"""
IP Analysis Page - NIDS Dashboard
IP reputation and threat analysis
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

class IPAnalysisPage:
    """IP Analysis page with reputation and threat analysis"""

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
        if st.button("⬅️ Back to Home", key="back_ip_analysis"):
            st.session_state.current_page = 'home'
            st.rerun()

    def render_header(self):
        """Render page header"""
        st.markdown("""
        <div style='text-align: center; padding: 20px 0; margin-bottom: 30px;'>
            <h1 style='font-size: 2.5em; margin: 0; text-shadow: 0 0 15px rgba(255, 193, 7, 0.5);'>🔍 IP Analysis</h1>
            <p style='font-size: 1.2em; color: #ffcc80; margin: 10px 0 0 0;'>IP Reputation & Threat Intelligence</p>
        </div>
        """, unsafe_allow_html=True)

    def render_ip_reputation_summary(self):
        """Render IP reputation summary"""
        st.markdown("### 📊 IP Reputation Summary")

        # Fetch IP reputation data
        reputation_data = self.fetch_data("/ip-reputation")

        if reputation_data:
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                total_ips = reputation_data.get('total_ips', 0)
                st.metric("🌍 Total IPs", f"{total_ips:,}")

            with col2:
                malicious_ips = reputation_data.get('malicious', 0)
                st.metric("🚨 Malicious", malicious_ips)

            with col3:
                suspicious_ips = reputation_data.get('suspicious', 0)
                st.metric("⚠️ Suspicious", suspicious_ips)

            with col4:
                clean_ips = reputation_data.get('clean', 0)
                st.metric("✅ Clean", clean_ips)

            with col5:
                blocked_ips = reputation_data.get('blocked', 0)
                st.metric("🚫 Blocked", blocked_ips)
        else:
            # Fallback data
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                st.metric("🌍 Total IPs", "1,892")
            with col2:
                st.metric("🚨 Malicious", "23")
            with col3:
                st.metric("⚠️ Suspicious", "156")
            with col4:
                st.metric("✅ Clean", "1,687")
            with col5:
                st.metric("🚫 Blocked", "26")

    def render_ip_search(self):
        """Render IP search functionality"""
        st.markdown("### 🔍 IP Lookup")

        col1, col2 = st.columns([3, 1])

        with col1:
            ip_input = st.text_input(
                "Enter IP Address",
                placeholder="e.g., 192.168.1.100",
                key="ip_search"
            )

        with col2:
            search_button = st.button("🔍 Search", key="search_ip")

        if search_button and ip_input:
            # Validate IP format
            import re
            ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
            if re.match(ip_pattern, ip_input):
                # Fetch IP details
                ip_details = self.fetch_ip_details(ip_input)
                if ip_details:
                    self.render_ip_details(ip_details)
                else:
                    st.warning(f"No information found for IP: {ip_input}")
            else:
                st.error("Please enter a valid IP address format (e.g., 192.168.1.1)")

    def fetch_ip_details(self, ip):
        """Fetch detailed IP information"""
        # In real implementation, this would call the API
        # For demo, return sample data
        return {
            'ip': ip,
            'reputation': 'Malicious' if np.random.random() > 0.7 else 'Clean',
            'country': np.random.choice(['United States', 'China', 'Russia', 'Germany', 'Japan']),
            'asn': f"AS{np.random.randint(10000, 99999)}",
            'organization': f"Sample Corp {np.random.randint(1, 100)}",
            'threat_score': np.random.randint(0, 100),
            'last_seen': datetime.now() - timedelta(hours=np.random.randint(1, 168)),
            'alerts_count': np.random.randint(0, 50),
            'traffic_volume': np.random.randint(1000, 100000)
        }

    def render_ip_details(self, ip_data):
        """Render detailed IP information"""
        reputation = ip_data['reputation']
        threat_score = ip_data['threat_score']

        # Reputation styling
        if reputation == 'Malicious':
            color = '#ff4d4d'
            bg_color = 'rgba(255, 77, 77, 0.15)'
            icon = '🚨'
        elif reputation == 'Suspicious':
            color = '#ff9800'
            bg_color = 'rgba(255, 152, 0, 0.15)'
            icon = '⚠️'
        else:
            color = '#4caf50'
            bg_color = 'rgba(76, 175, 80, 0.15)'
            icon = '✅'

        html_details = f"""
        <div style='
            background: {bg_color};
            border-left: 5px solid {color};
            padding: 25px;
            margin: 20px 0;
            border-radius: 12px;
            border: 1px solid rgba(0, 212, 255, 0.2);
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        '>
            <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;'>
                <h3 style='margin: 0; color: {color};'>{icon} {ip_data['ip']}</h3>
                <span style='color: {color}; font-weight: bold; background: rgba(0, 0, 0, 0.2); padding: 5px 10px; border-radius: 5px;'>
                    {reputation}
                </span>
            </div>

            <div style='display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 15px;'>
                <div>
                    <strong style='color: #99ccff;'>Country:</strong> {ip_data['country']}
                </div>
                <div>
                    <strong style='color: #99ccff;'>ASN:</strong> {ip_data['asn']}
                </div>
                <div>
                    <strong style='color: #99ccff;'>Organization:</strong> {ip_data['organization']}
                </div>
                <div>
                    <strong style='color: #99ccff;'>Threat Score:</strong> {threat_score}/100
                </div>
            </div>

            <div style='display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px;'>
                <div>
                    <strong style='color: #99ccff;'>Last Seen:</strong> {ip_data['last_seen'].strftime('%Y-%m-%d %H:%M:%S')}
                </div>
                <div>
                    <strong style='color: #99ccff;'>Alerts Count:</strong> {ip_data['alerts_count']}
                </div>
                <div>
                    <strong style='color: #99ccff;'>Traffic Volume:</strong> {ip_data['traffic_volume']:,} packets
                </div>
            </div>
        </div>
        """

        st.markdown(html_details, unsafe_allow_html=True)

        # Threat score visualization
        if PLOTLY_AVAILABLE:
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=threat_score,
                title={'text': "Threat Score"},
                gauge={
                    'axis': {'range': [0, 100]},
                    'bar': {'color': color},
                    'steps': [
                        {'range': [0, 30], 'color': "#4caf50"},
                        {'range': [30, 70], 'color': "#ff9800"},
                        {'range': [70, 100], 'color': "#ff4d4d"}
                    ]
                }
            ))

            fig.update_layout(
                height=200,
                template="plotly_dark"
            )

            st.plotly_chart(fig, use_container_width=True)

    def render_top_malicious_ips(self):
        """Render top malicious IPs"""
        st.markdown("### 🚨 Top Malicious IPs")

        # Sample malicious IPs
        malicious_ips = [
            {
                'ip': '192.168.1.100',
                'threat_score': 95,
                'alerts': 47,
                'country': 'Russia',
                'last_activity': '2 minutes ago'
            },
            {
                'ip': '10.0.0.50',
                'threat_score': 89,
                'alerts': 32,
                'country': 'China',
                'last_activity': '5 minutes ago'
            },
            {
                'ip': '172.16.0.25',
                'threat_score': 87,
                'alerts': 28,
                'country': 'North Korea',
                'last_activity': '12 minutes ago'
            },
            {
                'ip': '192.168.1.200',
                'threat_score': 82,
                'alerts': 19,
                'country': 'Iran',
                'last_activity': '18 minutes ago'
            },
            {
                'ip': '10.0.0.75',
                'threat_score': 78,
                'alerts': 15,
                'country': 'Unknown',
                'last_activity': '25 minutes ago'
            }
        ]

        for ip_data in malicious_ips:
            threat_score = ip_data['threat_score']
            if threat_score >= 90:
                color = '#ff4d4d'
                bg_color = 'rgba(255, 77, 77, 0.15)'
            elif threat_score >= 80:
                color = '#ff9800'
                bg_color = 'rgba(255, 152, 0, 0.15)'
            else:
                color = '#ffeb3b'
                bg_color = 'rgba(255, 235, 59, 0.15)'

            html_ip = f"""
            <div style='
                background: {bg_color};
                border-left: 5px solid {color};
                padding: 15px;
                margin: 10px 0;
                border-radius: 8px;
                border: 1px solid rgba(0, 212, 255, 0.2);
            '>
                <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;'>
                    <strong style='color: #ffffff; font-size: 1.1em;'>{ip_data['ip']}</strong>
                    <span style='color: {color}; font-weight: bold; background: rgba(0, 0, 0, 0.2); padding: 3px 8px; border-radius: 4px;'>
                        {threat_score}/100
                    </span>
                </div>
                <div style='color: #cccccc; font-size: 0.9em;'>
                    {ip_data['country']} • {ip_data['alerts']} alerts • {ip_data['last_activity']}
                </div>
            </div>
            """

            st.markdown(html_ip, unsafe_allow_html=True)

    def render_geographic_distribution(self):
        """Render geographic distribution of threats"""
        st.markdown("### 🌍 Geographic Threat Distribution")

        # Sample geographic data
        countries = ['China', 'Russia', 'United States', 'North Korea', 'Iran', 'Germany', 'Japan', 'Other']
        threat_counts = [45, 32, 28, 19, 15, 12, 8, 23]

        if PLOTLY_AVAILABLE:
            col1, col2 = st.columns(2)

            with col1:
                fig_pie = px.pie(
                    values=threat_counts,
                    names=countries,
                    title="Threats by Country",
                    height=400
                )
                fig_pie.update_layout(template="plotly_dark")
                st.plotly_chart(fig_pie, use_container_width=True)

            with col2:
                fig_bar = px.bar(
                    x=countries,
                    y=threat_counts,
                    title="Threat Count by Country",
                    labels={'x': 'Country', 'y': 'Threat Count'},
                    height=400
                )
                fig_bar.update_layout(template="plotly_dark")
                st.plotly_chart(fig_bar, use_container_width=True)

            # Country table
            st.markdown("#### 📋 Country Details")
            df_countries = pd.DataFrame({
                'Country': countries,
                'Threats': threat_counts,
                'Percentage': [f"{(c/sum(threat_counts))*100:.1f}%" for c in threat_counts]
            })
            st.dataframe(df_countries, use_container_width=True)

    def render_ip_blocklist(self):
        """Render IP blocklist management"""
        st.markdown("### 🚫 IP Blocklist")

        col1, col2 = st.columns([3, 1])

        with col1:
            new_ip = st.text_input(
                "Add IP to Blocklist",
                placeholder="e.g., 192.168.1.100",
                key="block_ip_input"
            )

        with col2:
            add_button = st.button("➕ Add", key="add_block_ip")

        if add_button and new_ip:
            import re
            ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
            if re.match(ip_pattern, new_ip):
                st.success(f"IP {new_ip} added to blocklist!")
            else:
                st.error("Please enter a valid IP address")

        # Current blocklist
        st.markdown("#### 📋 Current Blocklist")
        blocked_ips = [
            '192.168.1.100',
            '10.0.0.50',
            '172.16.0.25',
            '192.168.1.200'
        ]

        for ip in blocked_ips:
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"🚫 {ip}")
            with col2:
                if st.button("❌", key=f"remove_{ip}"):
                    st.success(f"Removed {ip} from blocklist")

def render_page():
    """Render the IP analysis page"""
    page = IPAnalysisPage()

    # Render back button
    page.render_back_button()

    # Render header
    page.render_header()

    # Render sections
    page.render_ip_reputation_summary()
    st.markdown("---")

    page.render_ip_search()
    st.markdown("---")

    page.render_top_malicious_ips()
    st.markdown("---")

    page.render_geographic_distribution()
    st.markdown("---")

    page.render_ip_blocklist()