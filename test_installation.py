"""
Test script to verify NIDS installation and components
"""

import sys
import os
import logging

# Setup path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def test_imports():
    """Test if all modules can be imported"""
    logger.info("Testing imports...")
    
    try:
        # Test config
        import config
        logger.info("  ✓ config module")
        
        # Test src modules
        from src.data_preprocessing import DataPreprocessor
        logger.info("  ✓ DataPreprocessor")
        
        from src.feature_engineering import FeatureEngineer, TrafficFeatureExtractor
        logger.info("  ✓ FeatureEngineer & TrafficFeatureExtractor")
        
        from src.models import create_model, create_ensemble
        logger.info("  ✓ Models")
        
        from src.traffic_monitor import TrafficMonitor, FlowAnalyzer
        logger.info("  ✓ TrafficMonitor & FlowAnalyzer")
        
        from src.alert_system import AlertManager, NotificationService, AttackLogger, IPTracker
        logger.info("  ✓ Alert System components")
        
        from src.api_server import create_api_server
        logger.info("  ✓ API Server")
        
        return True
    
    except ImportError as e:
        logger.error(f"  ✗ Import error: {e}")
        return False

def test_config():
    """Test configuration"""
    logger.info("\nTesting configuration...")
    
    try:
        from config import (
            BASE_DIR, DATA_DIR, MODEL_DIR, LOG_DIR,
            ATTACK_TYPES, FEATURE_NAMES, MODEL_PATH
        )
        
        logger.info(f"  ✓ Base directory: {BASE_DIR}")
        logger.info(f"  ✓ Data directory: {DATA_DIR}")
        logger.info(f"  ✓ Model directory: {MODEL_DIR}")
        logger.info(f"  ✓ Log directory: {LOG_DIR}")
        logger.info(f"  ✓ Attack types: {len(ATTACK_TYPES)}")
        logger.info(f"  ✓ Features: {len(FEATURE_NAMES)}")
        
        # Check if directories exist
        os.makedirs(DATA_DIR, exist_ok=True)
        os.makedirs(MODEL_DIR, exist_ok=True)
        os.makedirs(LOG_DIR, exist_ok=True)
        
        logger.info("  ✓ All directories created")
        
        return True
    
    except Exception as e:
        logger.error(f"  ✗ Config error: {e}")
        return False

def test_data_preprocessor():
    """Test data preprocessor"""
    logger.info("\nTesting DataPreprocessor...")
    
    try:
        from src.data_preprocessing import DataPreprocessor
        import numpy as np
        
        preprocessor = DataPreprocessor()
        logger.info("  ✓ DataPreprocessor instantiated")
        
        # Generate synthetic data for testing
        logger.info("  → Generating synthetic dataset...")
        preprocessor._generate_synthetic_data()
        logger.info("  ✓ Synthetic data generated")
        
        # Test preprocessing
        logger.info("  → Running preprocessing pipeline...")
        X_train, X_test, y_train, y_test = preprocessor.preprocess(use_cached=False)
        
        logger.info(f"  ✓ Training samples: {X_train.shape[0]}")
        logger.info(f"  ✓ Test samples: {X_test.shape[0]}")
        logger.info(f"  ✓ Features: {X_train.shape[1]}")
        logger.info(f"  ✓ Classes: {len(np.unique(y_train))}")
        
        return True, (X_train, X_test, y_train, y_test)
    
    except Exception as e:
        logger.error(f"  ✗ DataPreprocessor error: {e}")
        return False, None

def test_models(data):
    """Test model creation and training"""
    logger.info("\nTesting Models...")
    
    if data is None:
        logger.warning("  ⊘ Skipping model test (no data)")
        return False
    
    X_train, X_test, y_train, y_test = data
    
    try:
        from src.models import create_model
        
        # Test Random Forest
        logger.info("  → Testing Random Forest...")
        rf_model = create_model('random_forest')
        logger.info("  ✓ Random Forest created")
        
        # Test SVM
        logger.info("  → Testing SVM...")
        svm_model = create_model('svm')
        logger.info("  ✓ SVM created")
        
        logger.info("  → Training Random Forest (this may take a moment)...")
        rf_model.train(X_train[:100], y_train[:100])  # Train on subset
        logger.info("  ✓ Random Forest trained")
        
        # Test prediction
        prediction = rf_model.predict(X_test[:5])
        logger.info(f"  ✓ Predictions made: {prediction}")
        
        return True
    
    except Exception as e:
        logger.error(f"  ✗ Model error: {e}")
        return False

def test_traffic_monitor():
    """Test traffic monitor"""
    logger.info("\nTesting TrafficMonitor...")
    
    try:
        from src.traffic_monitor import TrafficMonitor
        
        monitor = TrafficMonitor()
        logger.info("  ✓ TrafficMonitor instantiated")
        
        # Test simulated traffic
        logger.info("  → Starting simulated traffic monitor...")
        monitor._start_simulated_monitoring()
        logger.info("  ✓ Simulated monitoring started")
        
        # Wait a bit for packets
        import time
        time.sleep(2)
        
        # Check captured packets
        summary = monitor.get_traffic_summary()
        logger.info(f"  ✓ Captured {summary['total_packets']} packets")
        logger.info(f"  ✓ Monitored {summary['total_ips']} IPs")
        
        monitor.stop_monitoring()
        logger.info("  ✓ Monitor stopped")
        
        return True
    
    except Exception as e:
        logger.error(f"  ✗ TrafficMonitor error: {e}")
        return False

def test_alert_system():
    """Test alert system"""
    logger.info("\nTesting Alert System...")
    
    try:
        from src.alert_system import AlertManager, IPTracker, AttackLogger
        
        # Test AlertManager
        alert_mgr = AlertManager()
        logger.info("  ✓ AlertManager instantiated")
        
        alert = alert_mgr.create_alert(
            alert_type='dos',
            severity='high',
            src_ip='192.168.1.100',
            dst_ip='192.168.1.1',
            description='Test alert',
            confidence=0.95
        )
        logger.info(f"  ✓ Alert created: {alert['id']}")
        
        # Test IPTracker
        ip_tracker = IPTracker()
        logger.info("  ✓ IPTracker instantiated")
        
        ip_tracker.add_activity('192.168.1.100', 'attack', {'type': 'dos'})
        reputation = ip_tracker.get_ip_reputation('192.168.1.100')
        logger.info(f"  ✓ IP reputation calculated: {reputation}")
        
        # Test AttackLogger
        logger.info("  → Testing AttackLogger...")
        attack_logger = AttackLogger()
        logger.info("  ✓ AttackLogger instantiated")
        
        return True
    
    except Exception as e:
        logger.error(f"  ✗ Alert System error: {e}")
        return False

def test_dependencies():
    """Test required dependencies"""
    logger.info("\nTesting Dependencies...")
    
    dependencies = {
        'numpy': 'NumPy',
        'pandas': 'Pandas',
        'sklearn': 'Scikit-Learn',
        'flask': 'Flask',
        'streamlit': 'Streamlit',
        'plotly': 'Plotly',
        'requests': 'Requests'
    }
    
    all_installed = True
    
    for module, name in dependencies.items():
        try:
            __import__(module)
            logger.info(f"  ✓ {name}")
        except ImportError:
            logger.warning(f"  ⊘ {name} (optional)")
            all_installed = False
    
    return all_installed

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print("NIDS Installation & Component Test".center(70))
    print("="*70 + "\n")
    
    results = {
        'imports': test_imports(),
        'config': test_config(),
        'dependencies': test_dependencies(),
    }
    
    # Test data preprocessing
    success, data = test_data_preprocessor()
    results['preprocessor'] = success
    
    # Test models
    results['models'] = test_models(data)
    
    # Test traffic monitor
    results['traffic_monitor'] = test_traffic_monitor()
    
    # Test alert system
    results['alert_system'] = test_alert_system()
    
    # Summary
    print("\n" + "="*70)
    print("Test Summary".center(70))
    print("="*70 + "\n")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{test_name.replace('_', ' ').title()}: {status}")
    
    print(f"\nResult: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("\n✓ All tests passed! NIDS is ready to use.")
        logger.info("\nNext steps:")
        logger.info("  1. Train model: python train_models.py")
        logger.info("  2. Start system: python main.py --api")
        logger.info("  3. Open dashboard: streamlit run dashboard/app.py")
        return 0
    else:
        logger.warning("\n⚠ Some tests failed. Please review the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
