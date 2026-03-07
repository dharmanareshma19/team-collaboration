"""
Configuration file for NIDS
"""
import os
from datetime import datetime

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "models")
LOG_DIR = os.path.join(BASE_DIR, "logs")
SRC_DIR = os.path.join(BASE_DIR, "src")

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# Dataset configurations
NSL_KDD_URL = "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTrain+.txt"
NSL_KDD_TEST_URL = "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTest+.txt"
DATASET_FILE = os.path.join(DATA_DIR, "kdd_train.csv")
TEST_DATASET_FILE = os.path.join(DATA_DIR, "kdd_test.csv")

# Model configurations
MODEL_PATH = os.path.join(MODEL_DIR, "trained_model.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")
ENCODER_PATH = os.path.join(MODEL_DIR, "encoder.pkl")

# Attack types
ATTACK_TYPES = {
    'normal': 0,
    'dos': 1,          # DoS/DDoS attacks
    'u2r': 2,          # User to Root
    'r2l': 3,          # Remote to Local (includes SQL Injection)
    'probe': 4         # Probing/Brute Force
}

ATTACK_NAMES = {v: k for k, v in ATTACK_TYPES.items()}

# Specific attacks
SPECIFIC_ATTACKS = {
    'back': 'dos', 'land': 'dos', 'neptune': 'dos', 'smurf': 'dos', 'teardrop': 'dos',
    'buffer_overflow': 'u2r', 'loadmodule': 'u2r', 'perl': 'u2r', 'rootkit': 'u2r',
    'ftp_write': 'r2l', 'guess_passwd': 'r2l', 'imap': 'r2l', 'multihop': 'r2l',
    'phf': 'r2l', 'spy': 'r2l', 'warezclient': 'r2l', 'warezmaster': 'r2l',
    'ipsweep': 'probe', 'nmap': 'probe', 'portsweep': 'probe', 'satan': 'probe'
}

# Feature names for NSL-KDD
FEATURE_NAMES = [
    'duration', 'protocol_type', 'service', 'flag', 'src_bytes', 'dst_bytes',
    'land', 'wrong_fragment', 'urgent', 'hot', 'num_failed_logins', 'logged_in',
    'num_compromised', 'root_shell', 'su_attempted', 'num_root', 'num_file_creations',
    'num_shells', 'num_access_files', 'num_outbound_cmds', 'is_host_login',
    'is_guest_login', 'count', 'srv_count', 'serror_rate', 'srv_serror_rate',
    'rerror_rate', 'srv_rerror_rate', 'same_srv_rate', 'diff_srv_rate',
    'srv_diff_host_rate', 'dst_host_count', 'dst_host_srv_count',
    'dst_host_same_srv_rate', 'dst_host_diff_srv_rate', 'dst_host_same_src_port_rate',
    'dst_host_srv_diff_host_rate', 'dst_host_serror_rate', 'dst_host_srv_serror_rate',
    'dst_host_rerror_rate', 'dst_host_srv_rerror_rate', 'label'
]

# ML Model configurations
TRAIN_TEST_SPLIT = 0.2
RANDOM_STATE = 42
N_ESTIMATORS = 100
MODEL_TYPE = 'random_forest'  # 'random_forest' or 'svm'

# Traffic monitoring
PACKET_SNIFF_TIMEOUT = 30  # seconds
PACKET_COUNT_LIMIT = 1000
MONITORING_INTERVAL = 5   # seconds

# Alert thresholds
ALERT_THRESHOLD = 0.7  # Confidence threshold for alerts
ALERT_COOLDOWN = 60    # seconds before alerting for same IP

# Dashboard
DASHBOARD_HOST = "localhost"
DASHBOARD_PORT = 8501

# Logging
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_LEVEL = 'INFO'

# Email notifications (optional)
ENABLE_EMAIL_ALERTS = False
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = ""
SENDER_PASSWORD = ""
RECIPIENT_EMAILS = []

# API Server
API_HOST = "127.0.0.1"
API_PORT = 5000

print(f"[CONFIG] Base directory: {BASE_DIR}")
print(f"[CONFIG] Data directory: {DATA_DIR}")
print(f"[CONFIG] Model directory: {MODEL_DIR}")
