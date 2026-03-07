"""
Main NIDS Training and Evaluation Script
Trains ML models on NSL-KDD dataset and evaluates performance
"""

import logging
import pickle
import joblib
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import *
from src.data_preprocessing import DataPreprocessor
from src.feature_engineering import FeatureEngineer
from src.models import create_model, create_ensemble

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, 'nids_training.log')),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def save_preprocessor(preprocessor, filepath):
    """Save preprocessor components"""
    try:
        joblib.dump(preprocessor.scaler, SCALER_PATH)
        joblib.dump(preprocessor.encoders, ENCODER_PATH)
        logger.info(f"Preprocessor saved to {SCALER_PATH} and {ENCODER_PATH}")
    except Exception as e:
        logger.error(f"Error saving preprocessor: {e}")


def load_preprocessor():
    """Load preprocessor components"""
    try:
        scaler = joblib.load(SCALER_PATH)
        encoders = joblib.load(ENCODER_PATH)
        logger.info("Preprocessor loaded successfully")
        return scaler, encoders
    except Exception as e:
        logger.warning(f"Could not load preprocessor: {e}")
        return None, None


def train_models():
    """Train NIDS models"""
    logger.info("="*80)
    logger.info("NETWORK INTRUSION DETECTION SYSTEM - TRAINING PHASE")
    logger.info("="*80)
    
    # Step 1: Data Preprocessing
    logger.info("\n[STEP 1] Data Preprocessing")
    logger.info("-" * 80)
    
    preprocessor = DataPreprocessor()
    X_train, X_test, y_train, y_test = preprocessor.preprocess(use_cached=True)
    
    # Save preprocessor
    save_preprocessor(preprocessor, SCALER_PATH)
    
    logger.info(f"Training samples: {X_train.shape[0]}")
    logger.info(f"Test samples: {X_test.shape[0]}")
    logger.info(f"Features: {X_train.shape[1]}")
    logger.info(f"Classes: {len(np.unique(y_train))}")
    
    # Step 2: Feature Engineering
    logger.info("\n[STEP 2] Feature Engineering")
    logger.info("-" * 80)
    
    # Note: Feature engineering could be applied here
    # For now, we'll use the preprocessed features directly
    logger.info("Using preprocessed features for model training")
    
    # Step 3: Model Training
    logger.info("\n[STEP 3] Model Training")
    logger.info("-" * 80)
    
    # Train Random Forest model
    logger.info("\nTraining Random Forest model...")
    rf_model = create_model('random_forest')
    rf_model.train(X_train, y_train)
    rf_metrics = rf_model.evaluate(X_test, y_test, verbose=True)
    
    # Save RF model
    rf_model.save_model(os.path.join(MODEL_DIR, 'random_forest_model.pkl'))
    
    # Train SVM model
    logger.info("\nTraining SVM model...")
    svm_model = create_model('svm')
    svm_model.train(X_train, y_train)
    svm_metrics = svm_model.evaluate(X_test, y_test, verbose=True)
    
    # Save SVM model
    svm_model.save_model(os.path.join(MODEL_DIR, 'svm_model.pkl'))
    
    # Step 4: Ensemble Model
    logger.info("\n[STEP 4] Ensemble Model Training")
    logger.info("-" * 80)
    
    ensemble = create_ensemble(['random_forest', 'svm'])
    ensemble.train_all(X_train, y_train)
    ensemble_accuracy = ensemble.evaluate(X_test, y_test)
    
    # Save ensemble models
    joblib.dump(ensemble, os.path.join(MODEL_DIR, 'ensemble_model.pkl'))
    
    # Step 5: Model Comparison
    logger.info("\n[STEP 5] Model Comparison")
    logger.info("-" * 80)
    
    logger.info("\nModel Performance Summary:")
    logger.info(f"\nRandom Forest:")
    logger.info(f"  Accuracy: {rf_metrics['accuracy']:.4f}")
    logger.info(f"  Precision: {rf_metrics['precision']:.4f}")
    logger.info(f"  Recall: {rf_metrics['recall']:.4f}")
    logger.info(f"  F1-Score: {rf_metrics['f1']:.4f}")
    
    logger.info(f"\nSVM:")
    logger.info(f"  Accuracy: {svm_metrics['accuracy']:.4f}")
    logger.info(f"  Precision: {svm_metrics['precision']:.4f}")
    logger.info(f"  Recall: {svm_metrics['recall']:.4f}")
    logger.info(f"  F1-Score: {svm_metrics['f1']:.4f}")
    
    logger.info(f"\nEnsemble:")
    logger.info(f"  Accuracy: {ensemble_accuracy:.4f}")
    
    # Select best model
    best_model = None
    best_accuracy = 0
    best_name = ""
    
    if rf_metrics['accuracy'] >= svm_metrics['accuracy'] and rf_metrics['accuracy'] >= ensemble_accuracy:
        best_model = rf_model
        best_accuracy = rf_metrics['accuracy']
        best_name = "Random Forest"
    elif svm_metrics['accuracy'] >= ensemble_accuracy:
        best_model = svm_model
        best_accuracy = svm_metrics['accuracy']
        best_name = "SVM"
    else:
        best_model = ensemble
        best_accuracy = ensemble_accuracy
        best_name = "Ensemble"
    
    logger.info(f"\n✓ Best Model: {best_name} (Accuracy: {best_accuracy:.4f})")
    
    # Save best model as default
    joblib.dump(best_model, MODEL_PATH)
    logger.info(f"Best model saved to {MODEL_PATH}")
    
    # Step 6: Feature Importance (for RF)
    logger.info("\n[STEP 6] Feature Importance Analysis")
    logger.info("-" * 80)
    
    if hasattr(rf_model, 'get_feature_importance'):
        importance = rf_model.get_feature_importance()
        if importance is not None:
            feature_names = preprocessor.get_feature_names()
            top_features = np.argsort(importance)[-10:][::-1]
            
            logger.info("Top 10 Important Features:")
            for i, idx in enumerate(top_features, 1):
                if idx < len(feature_names):
                    logger.info(f"  {i}. {feature_names[idx]}: {importance[idx]:.4f}")
    
    # Training summary
    logger.info("\n" + "="*80)
    logger.info("TRAINING COMPLETED SUCCESSFULLY")
    logger.info("="*80)
    logger.info(f"\nModels saved to: {MODEL_DIR}")
    logger.info(f"Scaler saved to: {SCALER_PATH}")
    logger.info(f"Encoders saved to: {ENCODER_PATH}")
    logger.info(f"Training log saved to: {os.path.join(LOG_DIR, 'nids_training.log')}")
    
    return {
        'rf_model': rf_model,
        'svm_model': svm_model,
        'ensemble': ensemble,
        'best_model': best_model,
        'best_name': best_name,
        'best_accuracy': best_accuracy,
        'rf_metrics': rf_metrics,
        'svm_metrics': svm_metrics,
        'preprocessor': preprocessor,
        'X_test': X_test,
        'y_test': y_test
    }


def evaluate_on_test_set(best_model, X_test, y_test):
    """Evaluate model on test set"""
    logger.info("\n[EVALUATION] Testing on unseen data")
    logger.info("-" * 80)
    
    metrics = best_model.evaluate(X_test, y_test, verbose=True)
    
    return metrics


def main():
    """Main entry point"""
    try:
        # Train models
        results = train_models()
        
        # Evaluate on test set
        evaluate_on_test_set(results['best_model'], results['X_test'], results['y_test'])
        
        logger.info("\n✅ NIDS training and evaluation completed successfully!")
        
        return True
        
    except Exception as e:
        logger.error(f"Error during training: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    import numpy as np
    
    success = main()
    sys.exit(0 if success else 1)
