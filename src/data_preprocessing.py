"""
Data preprocessing module for NSL-KDD dataset
Handles data loading, cleaning, and preparation for ML models
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import os
import logging
from urllib.request import urlopen
import io
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import *

logger = logging.getLogger(__name__)

class DataPreprocessor:
    """Handles data loading and preprocessing for NIDS"""
    
    def __init__(self):
        self.df_train = None
        self.df_test = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.scaler = None
        self.encoders = {}
        
    def download_dataset(self, url, filename):
        """Download NSL-KDD dataset from GitHub"""
        try:
            logger.info(f"Downloading dataset from {url}")
            response = urlopen(url)
            content = response.read()
            
            # Save to file
            with open(filename, 'wb') as f:
                f.write(content)
            
            logger.info(f"Dataset saved to {filename}")
            return True
        except Exception as e:
            logger.error(f"Error downloading dataset: {e}")
            return False
    
    def load_dataset(self, use_cached=True):
        """Load training and test datasets"""
        # Check if cached data exists
        if use_cached and os.path.exists(DATASET_FILE):
            logger.info(f"Loading cached dataset from {DATASET_FILE}")
            self.df_train = pd.read_csv(DATASET_FILE)
        else:
            # Download and load training data
            if not os.path.exists(DATASET_FILE):
                logger.info("Training data not found. Downloading...")
                if not self.download_dataset(NSL_KDD_URL, DATASET_FILE):
                    logger.warning("Failed to download training data. Using synthetic data.")
                    self._generate_synthetic_data()
                    return
            
            logger.info("Loading training dataset...")
            self.df_train = pd.read_csv(DATASET_FILE, header=None, names=FEATURE_NAMES)
        
        # Load test data if available
        if os.path.exists(TEST_DATASET_FILE):
            logger.info("Loading test dataset...")
            self.df_test = pd.read_csv(TEST_DATASET_FILE, header=None, names=FEATURE_NAMES)
        else:
            logger.info("Test dataset not found. Downloading...")
            if not self.download_dataset(NSL_KDD_TEST_URL, TEST_DATASET_FILE):
                logger.warning("Using train-test split instead")
                self.df_test = None
        
        logger.info(f"Training data shape: {self.df_train.shape}")
        if self.df_test is not None:
            logger.info(f"Test data shape: {self.df_test.shape}")
    
    def _generate_synthetic_data(self):
        """Generate synthetic dataset for demonstration"""
        logger.info("Generating synthetic dataset for demonstration")
        n_samples = 10000
        
        # Create synthetic features
        data = {
            'duration': np.random.randint(0, 300, n_samples),
            'protocol_type': np.random.choice(['tcp', 'udp', 'icmp'], n_samples),
            'service': np.random.choice(['http', 'ftp', 'ssh', 'smtp', 'dns', 'telnet'], n_samples),
            'flag': np.random.choice(['S0', 'S1', 'S2', 'S3', 'SF', 'SH'], n_samples),
            'src_bytes': np.random.randint(0, 10000, n_samples),
            'dst_bytes': np.random.randint(0, 10000, n_samples),
            'land': np.random.choice([0, 1], n_samples),
            'wrong_fragment': np.random.randint(0, 10, n_samples),
            'urgent': np.random.randint(0, 5, n_samples),
            'hot': np.random.randint(0, 5, n_samples),
            'num_failed_logins': np.random.randint(0, 5, n_samples),
            'logged_in': np.random.choice([0, 1], n_samples),
            'num_compromised': np.random.randint(0, 5, n_samples),
            'root_shell': np.random.choice([0, 1], n_samples),
            'su_attempted': np.random.choice([0, 1], n_samples),
            'num_root': np.random.randint(0, 5, n_samples),
            'num_file_creations': np.random.randint(0, 5, n_samples),
            'num_shells': np.random.randint(0, 5, n_samples),
            'num_access_files': np.random.randint(0, 5, n_samples),
            'num_outbound_cmds': np.random.randint(0, 5, n_samples),
            'is_host_login': np.random.choice([0, 1], n_samples),
            'is_guest_login': np.random.choice([0, 1], n_samples),
            'count': np.random.randint(1, 100, n_samples),
            'srv_count': np.random.randint(1, 100, n_samples),
            'serror_rate': np.random.rand(n_samples),
            'srv_serror_rate': np.random.rand(n_samples),
            'rerror_rate': np.random.rand(n_samples),
            'srv_rerror_rate': np.random.rand(n_samples),
            'same_srv_rate': np.random.rand(n_samples),
            'diff_srv_rate': np.random.rand(n_samples),
            'srv_diff_host_rate': np.random.rand(n_samples),
            'dst_host_count': np.random.randint(1, 50, n_samples),
            'dst_host_srv_count': np.random.randint(1, 50, n_samples),
            'dst_host_same_srv_rate': np.random.rand(n_samples),
            'dst_host_diff_srv_rate': np.random.rand(n_samples),
            'dst_host_same_src_port_rate': np.random.rand(n_samples),
            'dst_host_srv_diff_host_rate': np.random.rand(n_samples),
            'dst_host_serror_rate': np.random.rand(n_samples),
            'dst_host_srv_serror_rate': np.random.rand(n_samples),
            'dst_host_rerror_rate': np.random.rand(n_samples),
            'dst_host_srv_rerror_rate': np.random.rand(n_samples),
            'label': np.random.choice(['normal', 'dos', 'probe', 'r2l', 'u2r'], n_samples)
        }
        
        self.df_train = pd.DataFrame(data)
        logger.info(f"Synthetic data created with shape: {self.df_train.shape}")
    
    def clean_data(self):
        """Remove duplicates and handle missing values"""
        logger.info("Cleaning data...")
        
        # Remove duplicates
        initial_size = len(self.df_train)
        self.df_train = self.df_train.drop_duplicates()
        logger.info(f"Removed {initial_size - len(self.df_train)} duplicate rows")
        
        # Handle missing values
        missing = self.df_train.isnull().sum().sum()
        if missing > 0:
            logger.info(f"Found {missing} missing values. Filling with appropriate values...")
            self.df_train = self.df_train.fillna(self.df_train.mean(numeric_only=True))
        
        # Clean label column (remove any whitespace)
        if 'label' in self.df_train.columns:
            self.df_train['label'] = self.df_train['label'].str.strip()
    
    def encode_categorical_features(self):
        """Encode categorical features"""
        logger.info("Encoding categorical features...")
        
        categorical_cols = ['protocol_type', 'service', 'flag']
        
        for col in categorical_cols:
            if col in self.df_train.columns:
                if col not in self.encoders:
                    self.encoders[col] = LabelEncoder()
                    self.df_train[col] = self.encoders[col].fit_transform(
                        self.df_train[col].astype(str)
                    )
                else:
                    self.df_train[col] = self.encoders[col].transform(
                        self.df_train[col].astype(str)
                    )
                
                if self.df_test is not None and col in self.df_test.columns:
                    self.df_test[col] = self.encoders[col].transform(
                        self.df_test[col].astype(str)
                    )
        
        logger.info("Categorical features encoded")
    
    def prepare_data(self):
        """Prepare data for model training"""
        logger.info("Preparing data for model training...")
        
        # Map labels to attack categories
        self.df_train['label'] = self.df_train['label'].map(
            lambda x: ATTACK_TYPES.get(
                SPECIFIC_ATTACKS.get(x, x),
                ATTACK_TYPES.get(x, 0)
            )
        )
        
        # Separate features and labels
        X = self.df_train.drop('label', axis=1)
        y = self.df_train['label']
        
        # Handle test data
        if self.df_test is not None:
            self.df_test['label'] = self.df_test['label'].map(
                lambda x: ATTACK_TYPES.get(
                    SPECIFIC_ATTACKS.get(x, x),
                    ATTACK_TYPES.get(x, 0)
                )
            )
            self.X_test = self.df_test.drop('label', axis=1)
            self.y_test = self.df_test['label']
            
            # Train-test split using the provided test set
            self.X_train = X
            self.y_train = y
        else:
            # Use train-test split
            self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
                X, y, test_size=TRAIN_TEST_SPLIT, random_state=RANDOM_STATE, stratify=y
            )
        
        logger.info(f"Training data shape: {self.X_train.shape}")
        logger.info(f"Test data shape: {self.X_test.shape}")
    
    def scale_features(self):
        """Normalize/standardize features"""
        logger.info("Scaling features...")
        
        self.scaler = StandardScaler()
        self.X_train = self.scaler.fit_transform(self.X_train)
        self.X_test = self.scaler.transform(self.X_test)
        
        logger.info("Features scaled using StandardScaler")
    
    def get_feature_names(self):
        """Get feature names (excluding label)"""
        return [col for col in FEATURE_NAMES if col != 'label']
    
    def preprocess(self, use_cached=True):
        """Complete preprocessing pipeline"""
        logger.info("Starting data preprocessing pipeline...")
        
        self.load_dataset(use_cached)
        self.clean_data()
        self.encode_categorical_features()
        self.prepare_data()
        self.scale_features()
        
        logger.info("Data preprocessing completed successfully")
        
        return self.X_train, self.X_test, self.y_train, self.y_test


if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    
    # Run preprocessing
    preprocessor = DataPreprocessor()
    X_train, X_test, y_train, y_test = preprocessor.preprocess()
    
    print(f"\nPreprocessing Summary:")
    print(f"Training samples: {X_train.shape[0]}")
    print(f"Test samples: {X_test.shape[0]}")
    print(f"Features: {X_train.shape[1]}")
    print(f"Attack types: {np.unique(y_train)}")
