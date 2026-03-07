"""
Alert and notification system for NIDS
Handles alerts, notifications, and logging of detected attacks
"""

import logging
import json
from datetime import datetime, timedelta
from collections import defaultdict
import threading
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import queue
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import *

logger = logging.getLogger(__name__)


class AlertManager:
    """Manages alerts and notifications"""
    
    def __init__(self):
        self.alerts = []
        self.alert_history = defaultdict(list)
        self.cooldown_ips = {}
        self.alert_queue = queue.Queue()
        self.is_running = False
        self.notification_thread = None
        
    def create_alert(self, alert_type, severity, src_ip, dst_ip, description, confidence=0.0):
        """Create an alert"""
        alert = {
            'timestamp': datetime.now().isoformat(),
            'type': alert_type,
            'severity': severity,  # 'low', 'medium', 'high', 'critical'
            'src_ip': src_ip,
            'dst_ip': dst_ip,
            'description': description,
            'confidence': confidence,
            'id': f"{src_ip}_{dst_ip}_{datetime.now().timestamp()}"
        }
        
        self.alerts.append(alert)
        self.alert_queue.put(alert)
        self.alert_history[src_ip].append(alert)
        
        logger.warning(f"ALERT [{severity}]: {alert_type} from {src_ip} to {dst_ip} - {description}")
        
        return alert
    
    def check_cooldown(self, src_ip):
        """Check if IP is in cooldown period"""
        if src_ip not in self.cooldown_ips:
            return True
        
        last_alert = self.cooldown_ips[src_ip]
        if datetime.now() - last_alert > timedelta(seconds=ALERT_COOLDOWN):
            return True
        
        return False
    
    def set_cooldown(self, src_ip):
        """Set cooldown for IP"""
        self.cooldown_ips[src_ip] = datetime.now()
    
    def get_alerts(self, limit=100):
        """Get recent alerts"""
        return self.alerts[-limit:]
    
    def get_alerts_by_ip(self, src_ip, limit=50):
        """Get alerts for a specific IP"""
        return self.alert_history[src_ip][-limit:]
    
    def get_high_risk_ips(self):
        """Get IPs with multiple alerts"""
        ip_alert_count = {ip: len(alerts) for ip, alerts in self.alert_history.items()}
        return sorted(ip_alert_count.items(), key=lambda x: x[1], reverse=True)
    
    def export_alerts(self, filepath=None):
        """Export alerts to JSON file"""
        if filepath is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = os.path.join(LOG_DIR, f"alerts_{timestamp}.json")
        
        try:
            with open(filepath, 'w') as f:
                json.dump(self.alerts, f, indent=2, default=str)
            logger.info(f"Alerts exported to {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Error exporting alerts: {e}")
            return None
    
    def clear_old_alerts(self, hours=24):
        """Remove alerts older than specified hours"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        initial_count = len(self.alerts)
        
        self.alerts = [
            alert for alert in self.alerts
            if datetime.fromisoformat(alert['timestamp']) > cutoff_time
        ]
        
        removed = initial_count - len(self.alerts)
        logger.info(f"Removed {removed} old alerts")


class NotificationService:
    """Sends notifications for alerts"""
    
    def __init__(self, alert_manager):
        self.alert_manager = alert_manager
        self.is_running = False
        self.notification_thread = None
        
    def start(self):
        """Start notification service"""
        self.is_running = True
        self.notification_thread = threading.Thread(target=self._notification_loop, daemon=True)
        self.notification_thread.start()
        logger.info("Notification service started")
    
    def stop(self):
        """Stop notification service"""
        self.is_running = False
        logger.info("Notification service stopped")
    
    def _notification_loop(self):
        """Process notification queue"""
        while self.is_running:
            try:
                alert = self.alert_manager.alert_queue.get(timeout=1)
                self._send_notification(alert)
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Error in notification loop: {e}")
    
    def _send_notification(self, alert):
        """Send notification based on alert"""
        if alert['severity'] in ['high', 'critical']:
            self._send_email(alert)
            self._send_console_alert(alert)
        else:
            self._send_console_alert(alert)
    
    def _send_email(self, alert):
        """Send email notification"""
        if not ENABLE_EMAIL_ALERTS or not SENDER_EMAIL:
            return
        
        try:
            subject = f"NIDS Alert [{alert['severity'].upper()}]: {alert['type']}"
            body = f"""
Network Intrusion Detection System Alert

Type: {alert['type']}
Severity: {alert['severity']}
Confidence: {alert['confidence']:.2%}

Source IP: {alert['src_ip']}
Destination IP: {alert['dst_ip']}

Description: {alert['description']}

Time: {alert['timestamp']}
            """
            
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = ', '.join(RECIPIENT_EMAILS)
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SENDER_EMAIL, SENDER_PASSWORD)
                server.send_message(msg)
            
            logger.info(f"Email notification sent for alert: {alert['id']}")
        
        except Exception as e:
            logger.error(f"Error sending email notification: {e}")
    
    def _send_console_alert(self, alert):
        """Log alert to console"""
        severity_colors = {
            'low': '\033[94m',      # Blue
            'medium': '\033[93m',   # Yellow
            'high': '\033[91m',     # Red
            'critical': '\033[41m'  # Red background
        }
        reset_color = '\033[0m'
        
        color = severity_colors.get(alert['severity'], reset_color)
        
        alert_msg = f"""{color}
╔════════════════════════════════════════════════════════════╗
║ SECURITY ALERT - {alert['severity'].upper()}
╠════════════════════════════════════════════════════════════╣
║ Type: {alert['type']:<50}
║ Confidence: {alert['confidence']:.1%}
║ Source IP: {alert['src_ip']:<45}
║ Dest IP: {alert['dst_ip']:<47}
║ Description: {alert['description']:<41}
║ Time: {alert['timestamp']:<48}
╚════════════════════════════════════════════════════════════╝{reset_color}
        """
        
        logger.critical(alert_msg)
    
    def _send_sms(self, alert):
        """Send SMS notification (placeholder)"""
        # Would integrate with Twilio or similar service
        logger.info(f"SMS notification would be sent for: {alert['id']}")


class AttackLogger:
    """Logs detected attacks to files and database"""
    
    def __init__(self):
        self.log_file = os.path.join(LOG_DIR, 'attacks.json')
        self.csv_file = os.path.join(LOG_DIR, 'attacks.csv')
        
    def log_attack(self, alert, prediction=None, confidence=None):
        """Log attack to file"""
        try:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'alert_type': alert.get('type', 'UNKNOWN'),
                'severity': alert.get('severity', 'unknown'),
                'src_ip': alert.get('src_ip'),
                'dst_ip': alert.get('dst_ip'),
                'description': alert.get('description'),
                'prediction': prediction,
                'confidence': confidence,
                'raw_alert': alert
            }
            
            # Append to JSON log
            try:
                with open(self.log_file, 'r') as f:
                    logs = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                logs = []
            
            logs.append(log_entry)
            
            with open(self.log_file, 'w') as f:
                json.dump(logs, f, indent=2, default=str)
            
            # Also log to CSV
            self._log_to_csv(log_entry)
            
            logger.info(f"Attack logged: {alert['type']} from {alert['src_ip']}")
        
        except Exception as e:
            logger.error(f"Error logging attack: {e}")
    
    def _log_to_csv(self, log_entry):
        """Log to CSV file"""
        import csv
        
        try:
            headers = ['timestamp', 'alert_type', 'severity', 'src_ip', 'dst_ip', 'confidence']
            
            file_exists = os.path.exists(self.csv_file)
            
            with open(self.csv_file, 'a', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                
                if not file_exists:
                    writer.writeheader()
                
                writer.writerow({
                    'timestamp': log_entry['timestamp'],
                    'alert_type': log_entry['alert_type'],
                    'severity': log_entry['severity'],
                    'src_ip': log_entry['src_ip'],
                    'dst_ip': log_entry['dst_ip'],
                    'confidence': log_entry.get('confidence', 0)
                })
        
        except Exception as e:
            logger.error(f"Error logging to CSV: {e}")
    
    def get_attack_statistics(self):
        """Get statistics about logged attacks"""
        try:
            with open(self.log_file, 'r') as f:
                logs = json.load(f)
            
            stats = {
                'total_attacks': len(logs),
                'by_type': defaultdict(int),
                'by_severity': defaultdict(int),
                'by_src_ip': defaultdict(int)
            }
            
            for log in logs:
                stats['by_type'][log['alert_type']] += 1
                stats['by_severity'][log['severity']] += 1
                stats['by_src_ip'][log['src_ip']] += 1
            
            return dict(stats)
        
        except:
            return {'total_attacks': 0}


class IPTracker:
    """Track and analyze IP addresses"""
    
    def __init__(self):
        self.ip_reputation = {}
        self.ip_activities = defaultdict(list)
        self.blacklist = set()
        self.whitelist = set()
        
    def add_activity(self, src_ip, activity_type, details=None):
        """Record activity for an IP"""
        activity = {
            'timestamp': datetime.now().isoformat(),
            'type': activity_type,
            'details': details
        }
        
        self.ip_activities[src_ip].append(activity)
        
        # Update reputation
        self._update_reputation(src_ip)
    
    def _update_reputation(self, src_ip):
        """Update IP reputation score"""
        activities = self.ip_activities[src_ip]
        
        score = 0
        weight = {
            'attack': 10,
            'suspicious': 5,
            'normal': -1
        }
        
        for activity in activities[-100:]:  # Last 100 activities
            score += weight.get(activity['type'], 0)
        
        self.ip_reputation[src_ip] = max(0, min(100, score))
    
    def get_ip_reputation(self, src_ip):
        """Get reputation score for an IP"""
        return self.ip_reputation.get(src_ip, 0)
    
    def is_blacklisted(self, src_ip):
        """Check if IP is blacklisted"""
        return src_ip in self.blacklist
    
    def add_to_blacklist(self, src_ip):
        """Add IP to blacklist"""
        self.blacklist.add(src_ip)
        logger.warning(f"IP {src_ip} added to blacklist")
    
    def is_whitelisted(self, src_ip):
        """Check if IP is whitelisted"""
        return src_ip in self.whitelist
    
    def add_to_whitelist(self, src_ip):
        """Add IP to whitelist"""
        self.whitelist.add(src_ip)
        logger.info(f"IP {src_ip} added to whitelist")
    
    def get_ip_statistics(self, src_ip):
        """Get statistics for an IP"""
        activities = self.ip_activities[src_ip]
        
        return {
            'ip': src_ip,
            'reputation': self.get_ip_reputation(src_ip),
            'total_activities': len(activities),
            'is_blacklisted': self.is_blacklisted(src_ip),
            'is_whitelisted': self.is_whitelisted(src_ip),
            'recent_activities': activities[-10:]
        }


if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    
    print("Alert and Notification System loaded successfully")
