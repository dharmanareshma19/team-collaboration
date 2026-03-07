"""
API Server for NIDS Dashboard
Provides REST API endpoints for dashboard data and control
"""

from flask import Flask, jsonify, request, send_file
try:
    from flask_cors import CORS  # type: ignore
except (ImportError, ModuleNotFoundError):
    CORS = lambda x: x  # No-op if flask-cors not available
from datetime import datetime, timedelta
import json
import logging
import os
import sys
import io

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import *

logger = logging.getLogger(__name__)

class NIDSAPIServer:
    """REST API server for NIDS"""
    
    def __init__(self, alert_manager=None, traffic_monitor=None, ip_tracker=None):
        self.app = Flask(__name__)
        CORS(self.app)
        
        self.alert_manager = alert_manager
        self.traffic_monitor = traffic_monitor
        self.ip_tracker = ip_tracker
        
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup API routes"""
        
        @self.app.route('/api/health', methods=['GET'])
        def health():
            """Health check endpoint"""
            return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})
        
        @self.app.route('/api/alerts', methods=['GET'])
        def get_alerts():
            """Get recent alerts"""
            limit = request.args.get('limit', default=100, type=int)
            
            if self.alert_manager:
                alerts = self.alert_manager.get_alerts(limit=limit)
                return jsonify({
                    'count': len(alerts),
                    'alerts': alerts
                })
            return jsonify({'count': 0, 'alerts': []})
        
        @self.app.route('/api/alerts/<src_ip>', methods=['GET'])
        def get_alerts_by_ip(src_ip):
            """Get alerts for specific IP"""
            limit = request.args.get('limit', default=50, type=int)
            
            if self.alert_manager:
                alerts = self.alert_manager.get_alerts_by_ip(src_ip, limit=limit)
                return jsonify({
                    'src_ip': src_ip,
                    'count': len(alerts),
                    'alerts': alerts
                })
            return jsonify({'src_ip': src_ip, 'count': 0, 'alerts': []})
        
        @self.app.route('/api/alert-summary', methods=['GET'])
        def get_alert_summary():
            """Get alert summary statistics"""
            if self.alert_manager:
                alerts = self.alert_manager.get_alerts(limit=-1)  # All alerts
                
                summary = {
                    'total_alerts': len(alerts),
                    'by_severity': {},
                    'by_type': {},
                    'high_risk_ips': []
                }
                
                for alert in alerts:
                    severity = alert.get('severity', 'unknown')
                    alert_type = alert.get('type', 'unknown')
                    
                    summary['by_severity'][severity] = summary['by_severity'].get(severity, 0) + 1
                    summary['by_type'][alert_type] = summary['by_type'].get(alert_type, 0) + 1
                
                if self.ip_tracker:
                    high_risk_ips = self.ip_tracker.ip_reputation
                    summary['high_risk_ips'] = [
                        {'ip': ip, 'reputation': score}
                        for ip, score in sorted(high_risk_ips.items(), key=lambda x: x[1], reverse=True)[:10]
                    ]
                
                return jsonify(summary)
            
            return jsonify({
                'total_alerts': 0,
                'by_severity': {},
                'by_type': {},
                'high_risk_ips': []
            })
        
        @self.app.route('/api/traffic-summary', methods=['GET'])
        def get_traffic_summary():
            """Get traffic summary"""
            if self.traffic_monitor:
                summary = self.traffic_monitor.get_traffic_summary()
                return jsonify(summary)
            
            return jsonify({
                'total_packets': 0,
                'total_ips': 0,
                'traffic_stats': {}
            })
        
        @self.app.route('/api/traffic/recent', methods=['GET'])
        def get_recent_traffic():
            """Get recent traffic packets"""
            limit = request.args.get('limit', default=50, type=int)
            
            if self.traffic_monitor:
                packets = self.traffic_monitor.get_recent_packets(n=limit)
                return jsonify({
                    'count': len(packets),
                    'packets': packets
                })
            
            return jsonify({'count': 0, 'packets': []})
        
        @self.app.route('/api/traffic/flows', methods=['GET'])
        def get_traffic_flows():
            """Get flow statistics"""
            if self.traffic_monitor:
                flows = self.traffic_monitor.get_flow_statistics()
                return jsonify({
                    'total_flows': len(flows),
                    'flows': flows
                })
            
            return jsonify({'total_flows': 0, 'flows': {}})
        
        @self.app.route('/api/traffic/suspicious', methods=['GET'])
        def get_suspicious_flows():
            """Get suspicious flows"""
            threshold = request.args.get('threshold', default=100, type=int)
            
            if self.traffic_monitor:
                flows = self.traffic_monitor.get_suspicious_flows(threshold=threshold)
                return jsonify({
                    'count': len(flows),
                    'flows': flows
                })
            
            return jsonify({'count': 0, 'flows': {}})
        
        @self.app.route('/api/ip/<ip_address>', methods=['GET'])
        def get_ip_info(ip_address):
            """Get information about an IP"""
            if self.ip_tracker:
                stats = self.ip_tracker.get_ip_statistics(ip_address)
                return jsonify(stats)
            
            return jsonify({'ip': ip_address, 'reputation': 0})
        
        @self.app.route('/api/ip/<ip_address>/blacklist', methods=['POST'])
        def blacklist_ip(ip_address):
            """Add IP to blacklist"""
            if self.ip_tracker:
                self.ip_tracker.add_to_blacklist(ip_address)
                return jsonify({'status': 'success', 'message': f'IP {ip_address} blacklisted'})
            
            return jsonify({'status': 'error', 'message': 'IP tracker not available'}), 500
        
        @self.app.route('/api/ip/<ip_address>/whitelist', methods=['POST'])
        def whitelist_ip(ip_address):
            """Add IP to whitelist"""
            if self.ip_tracker:
                self.ip_tracker.add_to_whitelist(ip_address)
                return jsonify({'status': 'success', 'message': f'IP {ip_address} whitelisted'})
            
            return jsonify({'status': 'error', 'message': 'IP tracker not available'}), 500
        
        @self.app.route('/api/dashboard-data', methods=['GET'])
        def get_dashboard_data():
            """Get complete dashboard data"""
            data = {
                'timestamp': datetime.now().isoformat(),
                'alerts': {},
                'traffic': {},
                'ips': {}
            }
            
            if self.alert_manager:
                alerts = self.alert_manager.get_alerts(limit=100)
                data['alerts'] = {
                    'total': len(alerts),
                    'recent': alerts[-10:],
                    'by_severity': {}
                }
                
                for alert in alerts:
                    severity = alert.get('severity', 'unknown')
                    data['alerts']['by_severity'][severity] = data['alerts']['by_severity'].get(severity, 0) + 1
            
            if self.traffic_monitor:
                summary = self.traffic_monitor.get_traffic_summary()
                data['traffic'] = summary
            
            return jsonify(data)
        
        @self.app.route('/api/export/alerts', methods=['GET'])
        def export_alerts():
            """Export alerts as JSON"""
            if self.alert_manager:
                alerts = self.alert_manager.get_alerts(limit=-1)
                
                # Create in-memory JSON
                json_str = json.dumps(alerts, indent=2, default=str)
                
                return send_file(
                    io.BytesIO(json_str.encode()),
                    mimetype='application/json',
                    as_attachment=True,
                    download_name=f'alerts_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
                )
            
            return jsonify({'error': 'No alerts available'}), 404
        
        @self.app.route('/api/stats/summary', methods=['GET'])
        def get_stats_summary():
            """Get system statistics summary"""
            summary = {
                'timestamp': datetime.now().isoformat(),
                'uptime': 'N/A',
                'total_traffic': {
                    'packets': 0,
                    'ips_monitored': 0
                },
                'security': {
                    'total_alerts': 0,
                    'critical_alerts': 0,
                    'high_alerts': 0
                }
            }
            
            if self.traffic_monitor:
                traffic_summary = self.traffic_monitor.get_traffic_summary()
                summary['total_traffic']['packets'] = traffic_summary.get('total_packets', 0)
                summary['total_traffic']['ips_monitored'] = traffic_summary.get('total_ips', 0)
            
            if self.alert_manager:
                alerts = self.alert_manager.get_alerts(limit=-1)
                summary['security']['total_alerts'] = len(alerts)
                summary['security']['critical_alerts'] = len([a for a in alerts if a.get('severity') == 'critical'])
                summary['security']['high_alerts'] = len([a for a in alerts if a.get('severity') == 'high'])
            
            return jsonify(summary)
        
        @self.app.errorhandler(404)
        def not_found(error):
            return jsonify({'error': 'Endpoint not found'}), 404
        
        @self.app.errorhandler(500)
        def server_error(error):
            return jsonify({'error': 'Internal server error'}), 500
    
    def run(self, host=API_HOST, port=API_PORT, debug=False):
        """Run the API server"""
        logger.info(f"Starting NIDS API Server on {host}:{port}")
        self.app.run(host=host, port=port, debug=debug, use_reloader=False)


def create_api_server(alert_manager=None, traffic_monitor=None, ip_tracker=None):
    """Factory function to create API server"""
    return NIDSAPIServer(alert_manager, traffic_monitor, ip_tracker)


if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    
    # Create and run API server
    api_server = create_api_server()
    api_server.run(debug=True)
