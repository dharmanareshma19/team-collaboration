"""
Feature engineering module for NIDS
Handles feature extraction and selection
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import *

logger = logging.getLogger(__name__)

class FeatureEngineer:
    """Handles feature engineering and selection"""
    
    def __init__(self):
        self.feature_importance = None
        self.selected_features = None
        self.pca = None
        
    def extract_statistical_features(self, X, window_size=5):
        """Extract statistical features from sliding windows"""
        logger.info("Extracting statistical features...")
        
        if isinstance(X, np.ndarray):
            X = pd.DataFrame(X)
        
        features_df = X.copy()
        
        # Rolling statistics
        for col in X.columns:
            try:
                # Rolling mean
                features_df[f'{col}_rolling_mean'] = X[col].rolling(window=window_size, min_periods=1).mean()
                # Rolling std
                features_df[f'{col}_rolling_std'] = X[col].rolling(window=window_size, min_periods=1).std()
            except:
                continue
        
        logger.info(f"Extracted statistical features. New shape: {features_df.shape}")
        return features_df
    
    def extract_rate_features(self, X):
        """Extract rate-based features"""
        logger.info("Extracting rate-based features...")
        
        if isinstance(X, np.ndarray):
            X = pd.DataFrame(X)
        
        features_df = X.copy()
        
        # Protocol type encoding (if present)
        if 1 < X.shape[1]:  # Assuming protocol_type is one of the encoded features
            try:
                features_df['tcp_rate'] = (X.iloc[:, 1] == 0).astype(float)
            except:
                pass
        
        # Traffic volume features
        numeric_cols = X.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            features_df['total_traffic_volume'] = X[numeric_cols].sum(axis=1)
            features_df['avg_packet_size'] = X[numeric_cols].mean(axis=1)
        
        return features_df
    
    def select_top_features(self, X, y, top_n=20):
        """Select top features based on importance"""
        logger.info(f"Selecting top {top_n} features...")
        
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.preprocessing import StandardScaler
        
        # Ensure X is scaled
        if isinstance(X, pd.DataFrame):
            X_scaled = StandardScaler().fit_transform(X)
        else:
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
        
        # Train a quick random forest to get feature importance
        rf = RandomForestClassifier(n_estimators=50, random_state=RANDOM_STATE, n_jobs=-1)
        rf.fit(X_scaled, y)
        
        self.feature_importance = rf.feature_importances_
        
        # Get top features
        top_indices = np.argsort(self.feature_importance)[-top_n:][::-1]
        self.selected_features = top_indices
        
        logger.info(f"Top {top_n} features selected")
        logger.info(f"Feature importance range: {self.feature_importance.min():.4f} - {self.feature_importance.max():.4f}")
        
        return top_indices
    
    def apply_pca(self, X, n_components=30):
        """Apply PCA for dimensionality reduction"""
        logger.info(f"Applying PCA with {n_components} components...")
        
        # Scale features first
        if isinstance(X, pd.DataFrame):
            X_array = X.values
        else:
            X_array = X
        
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X_array)
        
        # Apply PCA
        self.pca = PCA(n_components=n_components)
        X_pca = self.pca.fit_transform(X_scaled)
        
        explained_variance = self.pca.explained_variance_ratio_.sum()
        logger.info(f"Explained variance: {explained_variance:.4f}")
        
        return X_pca
    
    def get_top_feature_names(self, feature_names, top_n=20):
        """Get names of top features"""
        if self.selected_features is None:
            return feature_names
        
        if isinstance(feature_names, pd.Index):
            feature_names = feature_names.tolist()
        
        return [feature_names[i] for i in self.selected_features[:top_n]]
    
    def engineer_features(self, X, y=None, select_top=True, use_pca=False):
        """Complete feature engineering pipeline"""
        logger.info("Starting feature engineering pipeline...")
        
        # Step 1: Extract features
        X_engineered = self.extract_statistical_features(X)
        X_engineered = self.extract_rate_features(X_engineered)
        
        # Step 2: Feature selection
        if select_top and y is not None:
            top_indices = self.select_top_features(X_engineered, y, top_n=20)
            X_engineered = X_engineered.iloc[:, top_indices]
        
        # Step 3: Apply PCA if needed
        if use_pca:
            X_engineered = self.apply_pca(X_engineered, n_components=30)
        
        logger.info(f"Feature engineering completed. Output shape: {X_engineered.shape}")
        
        return X_engineered


class TrafficFeatureExtractor:
    """Extract features from network packets"""
    
    def __init__(self):
        self.flow_dict = {}
        self.feature_names = [
            'duration', 'protocol_type', 'service', 'flag', 'src_bytes', 'dst_bytes',
            'land', 'wrong_fragment', 'urgent', 'hot', 'num_failed_logins', 'logged_in',
            'num_compromised', 'root_shell', 'su_attempted', 'num_root', 'num_file_creations',
            'num_shells', 'num_access_files', 'num_outbound_cmds', 'is_host_login',
            'is_guest_login', 'count', 'srv_count', 'serror_rate', 'srv_serror_rate',
            'rerror_rate', 'srv_rerror_rate', 'same_srv_rate', 'diff_srv_rate',
            'srv_diff_host_rate', 'dst_host_count', 'dst_host_srv_count',
            'dst_host_same_srv_rate', 'dst_host_diff_srv_rate', 'dst_host_same_src_port_rate',
            'dst_host_srv_diff_host_rate', 'dst_host_serror_rate', 'dst_host_srv_serror_rate',
            'dst_host_rerror_rate', 'dst_host_srv_rerror_rate'
        ]
    
    def extract_from_packet(self, packet_data):
        """Extract features from a single packet"""
        try:
            # This would be populated by actual packet sniffing
            # For now, return template
            features = {
                'duration': 0, 'protocol_type': 'tcp', 'service': 'http',
                'flag': 'S0', 'src_bytes': 0, 'dst_bytes': 0,
                'land': 0, 'wrong_fragment': 0, 'urgent': 0, 'hot': 0,
                'num_failed_logins': 0, 'logged_in': 0, 'num_compromised': 0,
                'root_shell': 0, 'su_attempted': 0, 'num_root': 0,
                'num_file_creations': 0, 'num_shells': 0, 'num_access_files': 0,
                'num_outbound_cmds': 0, 'is_host_login': 0, 'is_guest_login': 0,
                'count': 1, 'srv_count': 1, 'serror_rate': 0, 'srv_serror_rate': 0,
                'rerror_rate': 0, 'srv_rerror_rate': 0, 'same_srv_rate': 1.0,
                'diff_srv_rate': 0, 'srv_diff_host_rate': 0, 'dst_host_count': 1,
                'dst_host_srv_count': 1, 'dst_host_same_srv_rate': 1.0,
                'dst_host_diff_srv_rate': 0, 'dst_host_same_src_port_rate': 1.0,
                'dst_host_srv_diff_host_rate': 0, 'dst_host_serror_rate': 0,
                'dst_host_srv_serror_rate': 0, 'dst_host_rerror_rate': 0,
                'dst_host_srv_rerror_rate': 0
            }
            return features
        except Exception as e:
            logger.error(f"Error extracting features: {e}")
            return None


if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    
    # Example usage
    print("Feature Engineering Module loaded successfully")
