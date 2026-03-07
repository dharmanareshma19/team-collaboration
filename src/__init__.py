"""
NIDS - Network Intrusion Detection System
Source modules for ML-based network threat detection
"""

__version__ = "1.0.0"
__author__ = "NIDS Development Team"

from .data_preprocessing import DataPreprocessor
from .feature_engineering import FeatureEngineer, TrafficFeatureExtractor
from .models import create_model, create_ensemble, NIDSModel
from .traffic_monitor import TrafficMonitor, FlowAnalyzer
from .alert_system import AlertManager, NotificationService, AttackLogger, IPTracker
from .api_server import create_api_server

__all__ = [
    'DataPreprocessor',
    'FeatureEngineer',
    'TrafficFeatureExtractor',
    'create_model',
    'create_ensemble',
    'NIDSModel',
    'TrafficMonitor',
    'FlowAnalyzer',
    'AlertManager',
    'NotificationService',
    'AttackLogger',
    'IPTracker',
    'create_api_server'
]
