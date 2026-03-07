"""
Traffic Page - NIDS Dashboard
Network traffic monitoring and analysis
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

class TrafficPage:
    """Traffic page with network monitoring and analysis"""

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
        if st.button("⬅️ Back to Home", key="back_traffic"):
            st.session_state.current_page = 'home'
            st.rerun()

    def render_header(self):
        """Render page header"""
        st.markdown("""
        <div style='text-align: center; padding: 20px 0; margin-bottom: 30px;'>
            <h1 style='font-size: 2.5em; margin: 0; text-shadow: 0 0 15px rgba(0, 212, 255, 0.5);'>🌐 Network Traffic</h1>
            <p style='font-size: 1.2em; color: #99ccff; margin: 10px 0 0 0;'>Real-time Network Monitoring & Analysis</p>
        </div>
        """, unsafe_allow_html=True)

    def render_traffic_summary(self):
        """Render traffic summary metrics"""
        st.markdown("### 📊 Traffic Summary")

        # Fetch traffic summary
        summary_data = self.fetch_data("/traffic-summary")

        if summary_data:
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                total_packets = summary_data.get('total_packets', 0)
                st.metric("📦 Total Packets", f"{total_packets:,}")

            with col2:
                total_bytes = summary_data.get('total_bytes', 0)
                st.metric("💾 Total Bytes", f"{total_bytes:,}")

            with col3:
                active_flows = summary_data.get('active_flows', 0)
                st.metric("🔄 Active Flows", active_flows)

            with col4:
                unique_ips = summary_data.get('unique_ips', 0)
                st.metric("🌍 Unique IPs", unique_ips)

            with col5:
                avg_packet_size = summary_data.get('avg_packet_size', 0)
                st.metric("📏 Avg Packet Size", f"{avg_packet_size:.0f}B")
        else:
            # Fallback data
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                st.metric("📦 Total Packets", "45,231")
            with col2:
                st.metric("💾 Total Bytes", "12.5MB")
            with col3:
                st.metric("🔄 Active Flows", "1,247")
            with col4:
                st.metric("🌍 Unique IPs", "892")
            with col5:
                st.metric("📏 Avg Packet Size", "1,247B")

    def render_protocol_distribution(self):
        """Render protocol distribution"""
        st.markdown("### 🔍 Protocol Distribution")

        # Sample protocol data
        protocols = ['TCP', 'UDP', 'ICMP', 'HTTP', 'HTTPS', 'DNS', 'Other']
        counts = [15234, 8945, 2341, 5678, 4321, 1234, 987]

        if PLOTLY_AVAILABLE:
            col1, col2 = st.columns(2)

            with col1:
                fig_pie = px.pie(
                    values=counts,
                    names=protocols,
                    title="Traffic by Protocol",
                    height=400
                )
                fig_pie.update_layout(template="plotly_dark")
                st.plotly_chart(fig_pie, use_container_width=True)

            with col2:
                fig_bar = px.bar(
                    x=protocols,
                    y=counts,
                    title="Protocol Counts",
                    labels={'x': 'Protocol', 'y': 'Packet Count'},
                    height=400
                )
                fig_bar.update_layout(template="plotly_dark")
                st.plotly_chart(fig_bar, use_container_width=True)

            # Protocol table
            st.markdown("#### 📋 Protocol Details")
            df_protocols = pd.DataFrame({
                'Protocol': protocols,
                'Packets': counts,
                'Percentage': [f"{(c/sum(counts))*100:.1f}%" for c in counts]
            })
            st.dataframe(df_protocols, use_container_width=True)

    def render_top_ips(self):
        """Render top source and destination IPs"""
        st.markdown("### 🏆 Top IP Addresses")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 📤 Top Source IPs")
            # Sample source IPs
            src_ips = [
                ('192.168.1.100', 2341),
                ('10.0.0.50', 1892),
                ('172.16.0.25', 1456),
                ('192.168.1.200', 1234),
                ('10.0.0.75', 987)
            ]

            for ip, count in src_ips:
                st.write(f"**{ip}**: {count:,} packets")

        with col2:
            st.markdown("#### 📥 Top Destination IPs")
            # Sample destination IPs
            dst_ips = [
                ('192.168.1.1', 3456),
                ('8.8.8.8', 2341),
                ('192.168.1.254', 1987),
                ('10.0.0.1', 1654),
                ('172.16.0.1', 1432)
            ]

            for ip, count in dst_ips:
                st.write(f"**{ip}**: {count:,} packets")

    def render_traffic_flows(self):
        """Render active traffic flows"""
        st.markdown("### 🔄 Active Traffic Flows")

        # Sample flow data
        flows = [
            {
                'src_ip': '192.168.1.100',
                'dst_ip': '8.8.8.8',
                'protocol': 'UDP',
                'src_port': 53,
                'dst_port': 53,
                'packets': 234,
                'bytes': 18720,
                'duration': '2m 34s'
            },
            {
                'src_ip': '10.0.0.50',
                'dst_ip': '192.168.1.1',
                'protocol': 'TCP',
                'src_port': 44321,
                'dst_port': 80,
                'packets': 156,
                'bytes': 45678,
                'duration': '1m 45s'
            },
            {
                'src_ip': '172.16.0.25',
                'dst_ip': '10.0.0.1',
                'protocol': 'TCP',
                'src_port': 54321,
                'dst_port': 443,
                'packets': 89,
                'bytes': 23456,
                'duration': '45s'
            }
        ]

        # Display flows in a table
        df_flows = pd.DataFrame(flows)
        df_flows = df_flows[['src_ip', 'dst_ip', 'protocol', 'src_port', 'dst_port', 'packets', 'bytes', 'duration']]
        df_flows.columns = ['Source IP', 'Dest IP', 'Protocol', 'Src Port', 'Dst Port', 'Packets', 'Bytes', 'Duration']

        st.dataframe(df_flows, use_container_width=True, height=300)

        # Flow visualization
        if PLOTLY_AVAILABLE:
            st.markdown("#### 🌐 Flow Network Visualization")

            # Create network graph
            nodes = list(set([flow['src_ip'] for flow in flows] + [flow['dst_ip'] for flow in flows]))
            node_indices = {ip: i for i, ip in enumerate(nodes)}

            edge_x = []
            edge_y = []
            edge_text = []

            for flow in flows:
                src_idx = node_indices[flow['src_ip']]
                dst_idx = node_indices[flow['dst_ip']]

                edge_x.extend([src_idx, dst_idx, None])
                edge_y.extend([0, 1, None])  # Simple vertical layout
                edge_text.append(f"{flow['packets']} packets")

            fig = go.Figure()

            # Add edges
            fig.add_trace(go.Scatter(
                x=edge_x,
                y=edge_y,
                mode='lines',
                line=dict(width=2, color='#00d4ff'),
                hoverinfo='text',
                text=edge_text,
                showlegend=False
            ))

            # Add nodes
            fig.add_trace(go.Scatter(
                x=list(range(len(nodes))),
                y=[0] * len(nodes),
                mode='markers+text',
                marker=dict(size=20, color='#ff4d4d'),
                text=nodes,
                textposition="bottom center",
                showlegend=False
            ))

            fig.update_layout(
                title="Active Network Flows",
                height=300,
                template="plotly_dark",
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
            )

            st.plotly_chart(fig, use_container_width=True)

    def render_traffic_trends(self):
        """Render traffic trends over time"""
        st.markdown("### 📈 Traffic Trends")

        # Sample trend data
        time_points = pd.date_range(start=datetime.now() - timedelta(hours=24), end=datetime.now(), freq='H')
        packets_per_hour = np.random.poisson(500, len(time_points))
        bytes_per_hour = packets_per_hour * np.random.normal(1200, 200, len(time_points))

        if PLOTLY_AVAILABLE:
            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=time_points,
                y=packets_per_hour,
                mode='lines+markers',
                name='Packets/Hour',
                line=dict(color='#00d4ff', width=2),
                marker=dict(size=4),
                yaxis='y1'
            ))

            fig.add_trace(go.Scatter(
                x=time_points,
                y=bytes_per_hour,
                mode='lines+markers',
                name='Bytes/Hour',
                line=dict(color='#4caf50', width=2),
                marker=dict(size=4),
                yaxis='y2'
            ))

            fig.update_layout(
                title="Traffic Volume Trends (Last 24 Hours)",
                xaxis_title="Time",
                height=400,
                template="plotly_dark",
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                ),
                yaxis=dict(
                    title="Packets/Hour",
                    titlefont=dict(color="#00d4ff"),
                    tickfont=dict(color="#00d4ff")
                ),
                yaxis2=dict(
                    title="Bytes/Hour",
                    titlefont=dict(color="#4caf50"),
                    tickfont=dict(color="#4caf50"),
                    anchor="x",
                    overlaying="y",
                    side="right"
                )
            )

            st.plotly_chart(fig, use_container_width=True)

    def render_port_analysis(self):
        """Render port usage analysis"""
        st.markdown("### 🔌 Port Analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### 📤 Source Ports")
            # Sample source ports
            src_ports = [
                (443, 'HTTPS', 3456),
                (80, 'HTTP', 2341),
                (53, 'DNS', 1987),
                (22, 'SSH', 1654),
                (25, 'SMTP', 1432)
            ]

            for port, service, count in src_ports:
                st.write(f"**{port} ({service})**: {count:,} packets")

        with col2:
            st.markdown("#### 📥 Destination Ports")
            # Sample destination ports
            dst_ports = [
                (80, 'HTTP', 4567),
                (443, 'HTTPS', 3456),
                (53, 'DNS', 2341),
                (22, 'SSH', 1987),
                (25, 'SMTP', 1654)
            ]

            for port, service, count in dst_ports:
                st.write(f"**{port} ({service})**: {count:,} packets")

def render_page():
    """Render the traffic page"""
    page = TrafficPage()

    # Render back button
    page.render_back_button()

    # Render header
    page.render_header()

    # Render sections
    page.render_traffic_summary()
    st.markdown("---")

    page.render_protocol_distribution()
    st.markdown("---")

    page.render_top_ips()
    st.markdown("---")

    page.render_traffic_flows()
    st.markdown("---")

    page.render_traffic_trends()
    st.markdown("---")

    page.render_port_analysis()