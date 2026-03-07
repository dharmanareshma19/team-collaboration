"""
Main NIDS System Entry Point
Integrates all components: monitoring, detection, alerting, and dashboard
"""

import logging
import sys
import os
import threading
import time
import argparse
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import *
from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import TrafficFeatureExtractor
from src.models import NIDSModel
from src.traffic_monitor import TrafficMonitor, FlowAnalyzer
from src.alert_system import AlertManager, NotificationService, AttackLogger, IPTracker
from src.api_server import create_api_server
import joblib

# Setup logging
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, 'nids_main.log')),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class NIDSSystem:
    """Main NIDS System that integrates all components"""
    
    def __init__(self):
        self.is_running = False
        self.model = None
        self.scaler = None
        self.encoders = None
        self.feature_names = None
        
        # Create component instances
        self.traffic_monitor = TrafficMonitor()
        self.flow_analyzer = FlowAnalyzer()
        self.alert_manager = AlertManager()
        self.notification_service = NotificationService(self.alert_manager)
        self.attack_logger = AttackLogger()
        self.ip_tracker = IPTracker()
        self.feature_extractor = TrafficFeatureExtractor()
        self.api_server = create_api_server(
            self.alert_manager,
            self.traffic_monitor,
            self.ip_tracker
        )
        
        # Threads
        self.monitor_thread = None
        self.detection_thread = None
        self.api_thread = None
    
    def load_model(self):
        """Load trained model"""
        logger.info("Loading trained model...")
        
        try:
            self.model = joblib.load(MODEL_PATH)
            self.scaler = joblib.load(SCALER_PATH)
            self.encoders = joblib.load(ENCODER_PATH)
            
            # Get feature names from config
            self.feature_names = [name for name in FEATURE_NAMES if name != 'label']
            
            logger.info(f"Model loaded successfully: {self.model}")
            return True
        
        except FileNotFoundError:
            logger.error(f"Model not found at {MODEL_PATH}")
            logger.info("Please train the model first using: python train_models.py")
            return False
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def extract_features_from_packet(self, packet_data):
        """Extract ML features from network packet"""
        try:
            # Base features from packet
            features = {}
            
            # Protocol mapping
            protocol_map = {'TCP': 0, 'UDP': 1, 'ICMP': 2, 'OTHER': 3}
            
            # This is a simplified feature extraction
            # In production, this would extract real network features
            features_array = []
            
            # Fill with default values based on feature count
            feature_count = len(self.feature_names)
            
            for i in range(feature_count):
                # Simplified feature extraction
                if i == 0:  # duration
                    features_array.append(packet_data.get('packet_size', 0) / 1500.0)
                elif i == 1:  # protocol_type (encoded)
                    features_array.append(protocol_map.get(packet_data.get('protocol', 'OTHER'), 3))
                elif i == 4:  # src_bytes
                    features_array.append(packet_data.get('packet_size', 0))
                elif i == 5:  # dst_bytes
                    features_array.append(packet_data.get('packet_size', 0))
                else:
                    features_array.append(0.0)
            
            import numpy as np
            features_array = np.array([features_array], dtype=float)
            
            # Scale features
            if self.scaler:
                features_array = self.scaler.transform(features_array)
            
            return features_array
        
        except Exception as e:
            logger.debug(f"Error extracting features: {e}")
            return None
    
    def predict_attack(self, packet_data):
        """Predict if packet is malicious"""
        try:
            if self.model is None:
                return None, 0.0
            
            features = self.extract_features_from_packet(packet_data)
            
            if features is None:
                return None, 0.0
            
            # Make prediction
            prediction = self.model.predict(features)[0]
            
            # Get confidence
            if hasattr(self.model, 'predict_proba'):
                probabilities = self.model.predict_proba(features)[0]
                confidence = max(probabilities)
            else:
                confidence = 0.5
            
            return prediction, confidence
        
        except Exception as e:
            logger.debug(f"Error predicting attack: {e}")
            return None, 0.0
    
    def _monitoring_loop(self, interface=None):
        """Packet capture and processing loop"""
        logger.info("Starting traffic monitoring...")
        
        self.traffic_monitor.start_monitoring(interface=interface, packet_count=PACKET_COUNT_LIMIT)
        
        while self.is_running:
            try:
                # Get packet from queue
                if not self.traffic_monitor.packet_queue.empty():
                    packet_data = self.traffic_monitor.packet_queue.get(timeout=1)
                    
                    # Add to flow analyzer
                    self.flow_analyzer.add_packet(packet_data)
                    
                    # Process for detection
                    self.detection_thread = threading.Thread(
                        target=self._detection_loop,
                        args=(packet_data,),
                        daemon=True
                    )
                    self.detection_thread.start()
                
                time.sleep(0.01)
            
            except Exception as e:
                logger.debug(f"Error in monitoring loop: {e}")
                continue
    
    def _detection_loop(self, packet_data):
        """Attack detection loop"""
        try:
            src_ip = packet_data.get('src_ip', 'unknown')
            dst_ip = packet_data.get('dst_ip', 'unknown')
            
            # Check whitelist
            if self.ip_tracker.is_whitelisted(src_ip):
                return
            
            # Make prediction
            prediction, confidence = self.predict_attack(packet_data)
            
            if prediction is None:
                return
            
            # Map prediction to attack type
            attack_type = ATTACK_NAMES.get(prediction, 'UNKNOWN')
            
            # Check if it's an attack (not normal)
            if attack_type != 'normal' and confidence >= ALERT_THRESHOLD:
                
                # Check cooldown
                if not self.ip_tracker.is_blacklisted(src_ip) and self.alert_manager.check_cooldown(src_ip):
                    
                    # Determine severity
                    if confidence >= 0.9:
                        severity = 'critical'
                    elif confidence >= 0.8:
                        severity = 'high'
                    elif confidence >= 0.7:
                        severity = 'medium'
                    else:
                        severity = 'low'
                    
                    # Create alert
                    alert = self.alert_manager.create_alert(
                        alert_type=attack_type,
                        severity=severity,
                        src_ip=src_ip,
                        dst_ip=dst_ip,
                        description=f"Detected {attack_type} attack with {confidence:.1%} confidence",
                        confidence=confidence
                    )
                    
                    # Set cooldown
                    self.alert_manager.set_cooldown(src_ip)
                    
                    # Log attack
                    self.attack_logger.log_attack(alert, prediction, confidence)
                    
                    # Update IP reputation
                    self.ip_tracker.add_activity(src_ip, 'attack', {
                        'type': attack_type,
                        'confidence': confidence,
                        'dst_ip': dst_ip
                    })
            else:
                # Log normal activity
                self.ip_tracker.add_activity(src_ip, 'normal', {'packet': packet_data})
        
        except Exception as e:
            logger.debug(f"Error in detection loop: {e}")
    
    def start(self, interface=None, enable_api=True, enable_dashboard=False):
        """Start the NIDS system"""
        logger.info("="*80)
        logger.info("NETWORK INTRUSION DETECTION SYSTEM - STARTING")
        logger.info("="*80)
        
        # Load model
        if not self.load_model():
            logger.error("Failed to load model. Exiting.")
            return False
        
        self.is_running = True
        
        # Start components
        try:
            # Start notification service
            logger.info("Starting notification service...")
            self.notification_service.start()
            
            # Start traffic monitoring
            logger.info("Starting traffic monitoring...")
            monitor_thread = threading.Thread(
                target=self._monitoring_loop,
                args=(interface,),
                daemon=True
            )
            monitor_thread.start()
            
            # Start API server
            if enable_api:
                logger.info(f"Starting API server on {API_HOST}:{API_PORT}...")
                api_thread = threading.Thread(
                    target=self.api_server.run,
                    kwargs={'debug': False},
                    daemon=True
                )
                api_thread.start()
            
            # Start dashboard
            if enable_dashboard:
                logger.info("Dashboard can be started separately with: streamlit run dashboard/app.py")
            
            logger.info("\n✅ NIDS System is now running!")
            logger.info(f"API Server: http://{API_HOST}:{API_PORT}/api")
            logger.info(f"Dashboard: streamlit run dashboard/app.py")
            logger.info("\nPress Ctrl+C to stop...\n")
            
            # Keep system running
            while self.is_running:
                time.sleep(1)
        
        except KeyboardInterrupt:
            logger.info("\nShutdown signal received...")
            self.stop()
        
        except Exception as e:
            logger.error(f"Error starting NIDS: {e}", exc_info=True)
            self.stop()
            return False
        
        return True
    
    def stop(self):
        """Stop the NIDS system"""
        logger.info("Shutting down NIDS system...")
        
        self.is_running = False
        
        # Stop components
        self.traffic_monitor.stop_monitoring()
        self.notification_service.stop()
        
        # Print final statistics
        logger.info("\n" + "="*80)
        logger.info("NIDS SESSION SUMMARY")
        logger.info("="*80)
        logger.info(f"Packets captured: {self.traffic_monitor.packets_captured}")
        logger.info(f"Total alerts: {len(self.alert_manager.alerts)}")
        logger.info(f"IPs monitored: {len(self.ip_tracker.ip_activities)}")
        
        # Export final alerts
        alert_file = self.alert_manager.export_alerts()
        logger.info(f"Alerts exported to: {alert_file}")
        
        logger.info("\n✅ NIDS has been shut down gracefully")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Network Intrusion Detection System (NIDS)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start NIDS with default settings
  python main.py
  
  # Start with specific interface
  python main.py --interface eth0
  
  # Start with API and dashboard
  python main.py --api --dashboard
        """
    )
    
    parser.add_argument('--interface', '-i', help='Network interface to monitor', default=None)
    parser.add_argument('--api', action='store_true', help='Enable API server', default=True)
    parser.add_argument('--dashboard', action='store_true', help='Enable dashboard', default=False)
    parser.add_argument('--train', action='store_true', help='Train model first', default=False)
    
    args = parser.parse_args()
    
    # Train model if requested
    if args.train:
        logger.info("Training model...")
        import train_models
        if not train_models.main():
            logger.error("Model training failed!")
            return False
    
    # Create and start NIDS system
    nids = NIDSSystem()
    
    try:
        success = nids.start(
            interface=args.interface,
            enable_api=args.api,
            enable_dashboard=args.dashboard
        )
        return success
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
