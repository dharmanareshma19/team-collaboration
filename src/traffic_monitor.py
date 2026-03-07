"""
Real-time traffic monitoring module for NIDS
Captures and analyzes network packets in real-time
"""

import logging
import threading
import queue
import json
from datetime import datetime
from collections import defaultdict, deque
import numpy as np
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import *

logger = logging.getLogger(__name__)

try:
    from scapy.all import sniff, IP, TCP, UDP, ICMP  # type: ignore[reportMissingImports]
    SCAPY_AVAILABLE = True
except (ImportError, ModuleNotFoundError):
    SCAPY_AVAILABLE = False
    # Scapy not available - will use simulated traffic
    sniff = None
    IP = TCP = UDP = ICMP = None


class TrafficMonitor:
    """Real-time network traffic monitoring"""
    
    def __init__(self):
        self.packets_captured = 0
        self.packet_queue = queue.Queue()
        self.traffic_stats = defaultdict(lambda: defaultdict(int))
        self.flows = {}
        self.is_monitoring = False
        self.monitor_thread = None
        self.alert_queue = queue.Queue()
        self.packet_buffer = deque(maxlen=1000)
        
    def packet_callback(self, packet):
        """Callback for packet capture"""
        try:
            if IP in packet:
                src_ip = packet[IP].src
                dst_ip = packet[IP].dst
                protocol = packet[IP].proto
                
                # Extract port info
                src_port = None
                dst_port = None
                
                if TCP in packet:
                    src_port = packet[TCP].sport
                    dst_port = packet[TCP].dport
                    protocol_name = 'TCP'
                elif UDP in packet:
                    src_port = packet[UDP].sport
                    dst_port = packet[UDP].dport
                    protocol_name = 'UDP'
                elif ICMP in packet:
                    protocol_name = 'ICMP'
                else:
                    protocol_name = 'OTHER'
                
                # Extract packet size
                packet_size = len(packet)
                
                # Create flow key
                flow_key = f"{src_ip}:{src_port or 0}->{dst_ip}:{dst_port or 0}"
                
                packet_data = {
                    'timestamp': datetime.now().isoformat(),
                    'src_ip': src_ip,
                    'dst_ip': dst_ip,
                    'src_port': src_port,
                    'dst_port': dst_port,
                    'protocol': protocol_name,
                    'packet_size': packet_size,
                    'flow_key': flow_key
                }
                
                self.packet_queue.put(packet_data)
                self.packet_buffer.append(packet_data)
                
                # Update traffic stats
                self.traffic_stats[src_ip]['packets_sent'] += 1
                self.traffic_stats[src_ip]['bytes_sent'] += packet_size
                self.traffic_stats[dst_ip]['packets_received'] += 1
                self.traffic_stats[dst_ip]['bytes_received'] += packet_size
                
                self.packets_captured += 1
                
                if self.packets_captured % 100 == 0:
                    logger.debug(f"Captured {self.packets_captured} packets")
        
        except Exception as e:
            logger.debug(f"Error processing packet: {e}")
    
    def start_monitoring(self, interface=None, packet_count=PACKET_COUNT_LIMIT):
        """Start packet capture"""
        if not SCAPY_AVAILABLE:
            logger.warning("Scapy not available. Using simulated traffic monitor.")
            self._start_simulated_monitoring()
            return
        
        try:
            self.is_monitoring = True
            logger.info(f"Starting packet capture on interface: {interface or 'default'}")
            
            self.monitor_thread = threading.Thread(
                target=sniff,
                kwargs={
                    'prn': self.packet_callback,
                    'iface': interface,
                    'count': packet_count,
                    'store': False,
                    'timeout': PACKET_SNIFF_TIMEOUT
                },
                daemon=True
            )
            self.monitor_thread.start()
            
        except Exception as e:
            logger.error(f"Error starting traffic monitor: {e}")
            self._start_simulated_monitoring()
    
    def _start_simulated_monitoring(self):
        """Start simulated packet capture for testing"""
        logger.info("Starting simulated traffic monitor...")
        
        def simulate_traffic():
            import random
            import time
            
            ips = [f"192.168.1.{i}" for i in range(1, 50)]
            ports = [80, 443, 22, 23, 3389, 8080, 8443]
            protocols = ['TCP', 'UDP', 'ICMP']
            
            attempts = 0
            while self.is_monitoring and attempts < PACKET_COUNT_LIMIT:
                try:
                    src_ip = random.choice(ips)
                    dst_ip = random.choice(ips)
                    
                    if src_ip == dst_ip:
                        continue
                    
                    packet_data = {
                        'timestamp': datetime.now().isoformat(),
                        'src_ip': src_ip,
                        'dst_ip': dst_ip,
                        'src_port': random.choice(ports),
                        'dst_port': random.choice(ports),
                        'protocol': random.choice(protocols),
                        'packet_size': random.randint(64, 1500),
                        'flow_key': f"{src_ip}:{random.choice(ports)}->{dst_ip}:{random.choice(ports)}"
                    }
                    
                    self.packet_queue.put(packet_data)
                    self.packet_buffer.append(packet_data)
                    
                    self.traffic_stats[src_ip]['packets_sent'] += 1
                    self.traffic_stats[dst_ip]['packets_received'] += 1
                    
                    self.packets_captured += 1
                    attempts += 1
                    
                    time.sleep(0.01)
                    
                except Exception as e:
                    logger.debug(f"Error in simulated traffic: {e}")
            
            self.is_monitoring = False
        
        self.monitor_thread = threading.Thread(target=simulate_traffic, daemon=True)
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop packet capture"""
        self.is_monitoring = False
        logger.info("Traffic monitoring stopped")
        logger.info(f"Total packets captured: {self.packets_captured}")
    
    def get_traffic_summary(self):
        """Get traffic summary statistics"""
        total_packets = self.packets_captured
        total_ips = len(self.traffic_stats)
        
        return {
            'total_packets': total_packets,
            'total_ips': total_ips,
            'traffic_stats': dict(self.traffic_stats),
            'buffer_size': len(self.packet_buffer)
        }
    
    def get_recent_packets(self, n=50):
        """Get recent captured packets"""
        packets = list(self.packet_buffer)[-n:]
        return packets
    
    def get_flow_statistics(self):
        """Get flow-level statistics"""
        flows = {}
        
        for packet_data in self.packet_buffer:
            flow_key = packet_data['flow_key']
            
            if flow_key not in flows:
                flows[flow_key] = {
                    'packet_count': 0,
                    'total_bytes': 0,
                    'first_seen': packet_data['timestamp'],
                    'last_seen': packet_data['timestamp']
                }
            
            flows[flow_key]['packet_count'] += 1
            flows[flow_key]['total_bytes'] += packet_data['packet_size']
            flows[flow_key]['last_seen'] = packet_data['timestamp']
        
        return flows
    
    def get_suspicious_flows(self, threshold=100):
        """Identify potentially suspicious flows based on packet count"""
        flows = self.get_flow_statistics()
        suspicious = {k: v for k, v in flows.items() if v['packet_count'] > threshold}
        return suspicious


class FlowAnalyzer:
    """Analyze network flows for suspicious behavior"""
    
    def __init__(self):
        self.flows = defaultdict(lambda: {
            'packets': [],
            'start_time': None,
            'end_time': None,
            'packet_count': 0,
            'byte_count': 0
        })
    
    def add_packet(self, packet_data):
        """Add packet to flow"""
        flow_key = packet_data['flow_key']
        flow = self.flows[flow_key]
        
        if flow['start_time'] is None:
            flow['start_time'] = packet_data['timestamp']
        
        flow['packets'].append(packet_data)
        flow['packet_count'] += 1
        flow['byte_count'] += packet_data['packet_size']
        flow['end_time'] = packet_data['timestamp']
    
    def detect_dos_pattern(self, flow_key, threshold=1000):
        """Detect DoS attack pattern"""
        flow = self.flows[flow_key]
        
        if flow['packet_count'] > threshold:
            return True, flow['packet_count']
        
        return False, flow['packet_count']
    
    def detect_port_scan(self, src_ip, window_size=100):
        """Detect port scanning activity"""
        unique_ports = set()
        
        for flow_key, flow in self.flows.items():
            if flow_key.startswith(src_ip):
                parts = flow_key.split('->')
                if len(parts) > 0:
                    dst_port = parts[0].split(':')[-1]
                    unique_ports.add(dst_port)
        
        if len(unique_ports) > window_size:
            return True, len(unique_ports)
        
        return False, len(unique_ports)
    
    def get_flow_metrics(self, flow_key):
        """Get metrics for a specific flow"""
        flow = self.flows[flow_key]
        
        metrics = {
            'flow_key': flow_key,
            'packet_count': flow['packet_count'],
            'total_bytes': flow['byte_count'],
            'duration': None,
            'avg_packet_size': flow['byte_count'] / flow['packet_count'] if flow['packet_count'] > 0 else 0
        }
        
        if flow['start_time'] and flow['end_time']:
            try:
                from datetime import datetime
                start = datetime.fromisoformat(flow['start_time'])
                end = datetime.fromisoformat(flow['end_time'])
                metrics['duration'] = (end - start).total_seconds()
            except:
                metrics['duration'] = 0
        
        return metrics


if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    
    print("Traffic Monitor Module loaded successfully")
