"""
Machine Learning models for NIDS
Implements Random Forest and SVM classifiers
"""

import pickle
import joblib
import logging
import os
import numpy as np
import sys
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import (
    classification_report, confusion_matrix, accuracy_score, 
    precision_score, recall_score, f1_score, roc_auc_score
)
import matplotlib.pyplot as plt
import seaborn as sns

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import *

logger = logging.getLogger(__name__)

class NIDSModel:
    """Base class for NIDS models"""
    
    def __init__(self, model_type='random_forest'):
        self.model = None
        self.model_type = model_type
        self.training_history = {
            'accuracy': [],
            'precision': [],
            'recall': [],
            'f1': []
        }
        
    def build_model(self, **kwargs):
        """Build ML model"""
        if self.model_type == 'random_forest':
            self.model = RandomForestClassifier(
                n_estimators=kwargs.get('n_estimators', N_ESTIMATORS),
                max_depth=kwargs.get('max_depth', 20),
                min_samples_split=kwargs.get('min_samples_split', 2),
                random_state=RANDOM_STATE,
                n_jobs=-1,
                class_weight='balanced'
            )
            logger.info(f"Random Forest model created with {N_ESTIMATORS} estimators")
        
        elif self.model_type == 'svm':
            self.model = SVC(
                kernel=kwargs.get('kernel', 'rbf'),
                C=kwargs.get('C', 1.0),
                gamma=kwargs.get('gamma', 'scale'),
                probability=True,
                random_state=RANDOM_STATE
            )
            logger.info(f"SVM model created with {kwargs.get('kernel', 'rbf')} kernel")
        
        else:
            raise ValueError(f"Unsupported model type: {self.model_type}")
    
    def train(self, X_train, y_train):
        """Train the model"""
        if self.model is None:
            self.build_model()
        
        logger.info(f"Training {self.model_type} model...")
        self.model.fit(X_train, y_train)
        logger.info("Model training completed")
    
    def predict(self, X):
        """Make predictions"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        return self.model.predict(X)
    
    def predict_proba(self, X):
        """Get probability predictions"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        return self.model.predict_proba(X)
    
    def evaluate(self, X_test, y_test, verbose=True):
        """Evaluate model performance"""
        logger.info("Evaluating model...")
        
        y_pred = self.predict(X_test)
        y_proba = self.predict_proba(X_test)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        
        # Calculate ROC-AUC for binary case
        try:
            if len(np.unique(y_test)) == 2:
                roc_auc = roc_auc_score(y_test, y_proba[:, 1])
            else:
                roc_auc = roc_auc_score(y_test, y_proba, multi_class='ovr', zero_division=0)
        except:
            roc_auc = 0.0
        
        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'roc_auc': roc_auc,
            'confusion_matrix': confusion_matrix(y_test, y_pred),
            'classification_report': classification_report(y_test, y_pred)
        }
        
        if verbose:
            logger.info(f"Accuracy: {accuracy:.4f}")
            logger.info(f"Precision: {precision:.4f}")
            logger.info(f"Recall: {recall:.4f}")
            logger.info(f"F1-Score: {f1:.4f}")
            logger.info(f"ROC-AUC: {roc_auc:.4f}")
            logger.info("\nClassification Report:")
            logger.info(metrics['classification_report'])
        
        return metrics
    
    def save_model(self, filepath=MODEL_PATH):
        """Save trained model to file"""
        try:
            joblib.dump(self.model, filepath)
            logger.info(f"Model saved to {filepath}")
        except Exception as e:
            logger.error(f"Error saving model: {e}")
    
    def load_model(self, filepath=MODEL_PATH):
        """Load model from file"""
        try:
            self.model = joblib.load(filepath)
            logger.info(f"Model loaded from {filepath}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
    
    def get_feature_importance(self):
        """Get feature importance scores"""
        if self.model_type == 'random_forest' and hasattr(self.model, 'feature_importances_'):
            return self.model.feature_importances_
        else:
            logger.warning("Feature importance not available for this model type")
            return None
    
    def get_top_features(self, n=10):
        """Get top n important features"""
        importance = self.get_feature_importance()
        if importance is not None:
            top_indices = np.argsort(importance)[-n:][::-1]
            return top_indices
        return None


class EnsembleModel:
    """Ensemble of multiple models for better predictions"""
    
    def __init__(self, models=None):
        self.models = models or []
        self.weights = None
    
    def add_model(self, model):
        """Add a model to the ensemble"""
        self.models.append(model)
    
    def train_all(self, X_train, y_train):
        """Train all models"""
        for i, model in enumerate(self.models):
            logger.info(f"Training model {i+1}/{len(self.models)}")
            model.train(X_train, y_train)
    
    def predict(self, X, voting='hard'):
        """Ensemble prediction"""
        predictions = []
        for model in self.models:
            if voting == 'soft':
                predictions.append(model.predict_proba(X))
            else:
                predictions.append(model.predict(X))
        
        if voting == 'soft':
            # Average probabilities
            avg_proba = np.mean(predictions, axis=0)
            return np.argmax(avg_proba, axis=1)
        else:
            # Majority voting
            predictions = np.array(predictions)
            return np.apply_along_axis(
                lambda x: np.bincount(x.astype(int)).argmax() if len(np.bincount(x.astype(int))) > 0 else 0,
                axis=0,
                arr=predictions.T
            )
    
    def evaluate(self, X_test, y_test):
        """Evaluate ensemble"""
        y_pred = self.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        logger.info(f"Ensemble Accuracy: {accuracy:.4f}")
        return accuracy


def create_model(model_type='random_forest'):
    """Factory function to create models"""
    model = NIDSModel(model_type=model_type)
    model.build_model()
    return model


def create_ensemble(model_types=None):
    """Create an ensemble of models"""
    if model_types is None:
        model_types = ['random_forest', 'svm']
    
    ensemble = EnsembleModel()
    for model_type in model_types:
        model = create_model(model_type)
        ensemble.add_model(model)
    
    return ensemble


if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    
    print("Models module loaded successfully")
