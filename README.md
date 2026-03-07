# Network Intrusion Detection System (NIDS) using Machine Learning

A comprehensive, production-ready Network Intrusion Detection System (NIDS) built with Python and Machine Learning. This system monitors network traffic in real-time, detects malicious activities, and classifies various types of attacks including DDoS, SQL Injection, Brute Force, and more.

## 🎯 Features

### Core Capabilities
- **Real-time Traffic Monitoring**: Captures and analyzes network packets in real-time
- **ML-Based Attack Detection**: Uses trained Random Forest and SVM models
- **Multi-Attack Classification**: Detects DDoS, SQL Injection, Brute Force, Port Scanning, and more
- **Alert & Notification System**: Sends real-time alerts for detected threats
- **Attack Logging**: Comprehensive logging of detected attacks to JSON and CSV formats
- **IP Reputation Tracking**: Tracks and scores IP addresses based on behavior
- **Interactive Dashboard**: Real-time visualization of traffic and alerts
- **REST API**: Complete API for dashboard integration and external systems

### Technical Features
- **NSL-KDD Dataset Support**: Uses industry-standard network intrusion dataset
- **Advanced Data Preprocessing**: Handles categorical encoding, feature scaling, normalization
- **Feature Engineering**: Statistical and rate-based feature extraction
- **Multiple ML Models**: Random Forest, SVM, and Ensemble approaches
- **Performance Metrics**: Accuracy, Precision, Recall, F1-Score, ROC-AUC
- **Configurable Thresholds**: Customizable alert sensitivity and cooldown periods
- **Email Alerts**: Optional email notifications for critical threats
- **Blacklist/Whitelist Management**: Manage known malicious or trusted IPs

## 📋 Project Structure

```
NIDS/
├── config.py                  # System configuration
├── main.py                    # Main system entry point
├── train_models.py            # Model training script
├── requirements.txt           # Python dependencies
├── README.md                  # This file
│
├── src/                       # Source code
│   ├── data_preprocessing.py  # Data loading and preprocessing
│   ├── feature_engineering.py # Feature extraction and selection
│   ├── models.py             # ML model definitions
│   ├── traffic_monitor.py    # Packet capture and analysis
│   ├── alert_system.py       # Alert management and logging
│   └── api_server.py         # REST API server
│
├── dashboard/                # Streamlit dashboard
│   └── app.py               # Interactive dashboard interface
│
├── data/                     # Data directory (auto-created)
│   ├── kdd_train.csv        # Training dataset
│   └── kdd_test.csv         # Test dataset
│
├── models/                   # Trained models (auto-created)
│   ├── trained_model.pkl    # Best trained model
│   ├── random_forest_model.pkl
│   ├── svm_model.pkl
│   ├── scaler.pkl           # Feature scaler
│   └── encoder.pkl          # Categorical encoders
│
├── logs/                     # Log files (auto-created)
│   ├── nids_main.log
│   ├── nids_training.log
│   ├── attacks.json         # Attack log
│   └── alerts_YYYYMMDD_HHMMSS.json
│
└── tests/                    # Unit tests (optional)
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- Windows, macOS, or Linux
- Administrator/sudo access (for packet capture)
- At least 2GB RAM for model training

### Installation

1. **Clone/Download the project**
```bash
cd NIDS
```

2. **Create a Python virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

### Quick Start

#### Step 1: Train the Models
```bash
python train_models.py
```

This will:
- Download the NSL-KDD dataset (or use synthetic data)
- Preprocess and engineer features
- Train Random Forest and SVM models
- Evaluate performance on test data
- Save trained models to `models/` directory

Expected output:
```
[INFO] Training Random Forest model...
[INFO] Accuracy: 0.9876
[INFO] Precision: 0.9834
[INFO] Recall: 0.9812
[INFO] F1-Score: 0.9823
```

#### Step 2: Start the NIDS System
```bash
python main.py
```

Or with specific options:
```bash
python main.py --interface eth0 --api
```

#### Step 3: Open the Dashboard
In a new terminal:
```bash
streamlit run dashboard/app.py
```

The dashboard will open at `http://localhost:8501`

## 📖 Usage Examples

### Basic Usage
```bash
# Start NIDS with default settings
python main.py

# Start NIDS with API server
python main.py --api

# Start NIDS with dashboard
python main.py --api --dashboard

# Train model before starting
python main.py --train --api
```

### Specifying Network Interface
```bash
# Monitor specific interface (Linux/macOS)
python main.py --interface eth0

# List available interfaces
python -c "from scapy.all import get_if_list; print(get_if_list())"
```

### API Endpoints

Once the API server is running on `http://localhost:5000`:

```bash
# Get recent alerts
curl http://localhost:5000/api/alerts?limit=50

# Get alerts for specific IP
curl http://localhost:5000/api/alerts/192.168.1.1

# Get traffic summary
curl http://localhost:5000/api/traffic-summary

# Get dashboard data
curl http://localhost:5000/api/dashboard-data

# Blacklist an IP
curl -X POST http://localhost:5000/api/ip/192.168.1.100/blacklist

# Whitelist an IP
curl -X POST http://localhost:5000/api/ip/192.168.1.1/whitelist

# Export alerts as JSON
curl http://localhost:5000/api/export/alerts > alerts.json
```

## ⚙️ Configuration

Edit `config.py` to customize:

### Dataset Configuration
```python
NSL_KDD_URL = "https://..."  # Dataset source
DATASET_FILE = "data/kdd_train.csv"
TRAIN_TEST_SPLIT = 0.2
```

### Model Configuration
```python
N_ESTIMATORS = 100          # Random Forest trees
MODEL_TYPE = 'random_forest'  # or 'svm'
RANDOM_STATE = 42
```

### Traffic Monitoring
```python
PACKET_SNIFF_TIMEOUT = 30   # Capture duration in seconds
PACKET_COUNT_LIMIT = 1000   # Max packets to capture
MONITORING_INTERVAL = 5     # Analysis interval in seconds
```

### Alert Configuration
```python
ALERT_THRESHOLD = 0.7       # Confidence threshold (0-1)
ALERT_COOLDOWN = 60         # Cooldown between alerts for same IP (seconds)
```

### Email Notifications
```python
ENABLE_EMAIL_ALERTS = True
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password"
RECIPIENT_EMAILS = ["admin@example.com"]
```

### Dashboard
```python
DASHBOARD_HOST = "localhost"
DASHBOARD_PORT = 8501
```

## 📊 Dashboard Features

The interactive Streamlit dashboard provides:

### 📈 System Overview
- Total alerts and recent activity
- Packets captured and IPs monitored
- Critical alert count

### 🚨 Alert Management
- Real-time alert feed
- Alerts filtered by severity and type
- Alert distribution charts
- Search and filter capabilities

### 📊 Traffic Analysis
- Recent packet capture visualization
- Flow analysis and statistics
- Suspicious flow detection
- Protocol distribution

### 🔍 IP Analysis & Reputation
- High-risk IP tracking
- IP reputation scoring
- Attack history per IP
- Blacklist/whitelist management

### ⚙️ Settings
- Configurable refresh rates
- Alert threshold adjustment
- Data export functionality

## 🤖 Machine Learning Models

### Random Forest
- **Pros**: Fast inference, feature importance, handles non-linear patterns
- **Cons**: Less accurate on some attack types
- **Best for**: General-purpose detection

### Support Vector Machine (SVM)
- **Pros**: Excellent for binary classification, good generalization
- **Cons**: Slower training, requires more tuning
- **Best for**: Precise threat identification

### Ensemble
- **Pros**: Combines strengths of multiple models
- **Cons**: Slower inference
- **Best for**: Maximum accuracy requirements

## 🔐 Attack Types Detected

The system classifies and detects:

| Attack Category | Examples |
|---|---|
| **DoS/DDoS** | Neptune, Smurf, Teardrop, Back, Land |
| **User to Root** | Buffer Overflow, Loadmodule, Perl, Rootkit |
| **Remote to Local** | FTP Write, Guess Password, IMAP, SQL Injection |
| **Probing/Brute Force** | NMAP, Port Sweep, IP Sweep, Satan |
| **Normal Traffic** | Legitimate connections |

## 📝 Logging

All activities are logged to the `logs/` directory:

- **nids_main.log**: Main system operations
- **nids_training.log**: Model training details
- **attacks.json**: Detailed attack records
- **attacks.csv**: Attack summary in CSV format
- **alerts_YYYYMMDD_HHMMSS.json**: Timestamped alert exports

Sample attack log entry:
```json
{
  "timestamp": "2024-01-15T10:30:45.123456",
  "alert_type": "dos",
  "severity": "critical",
  "src_ip": "192.168.1.100",
  "dst_ip": "192.168.1.1",
  "confidence": 0.95,
  "description": "Detected dos attack with 95.0% confidence"
}
```

## 🔄 Data Flow

```
Network Traffic
      ↓
[Traffic Monitor] → Packet Capture
      ↓
[Feature Extraction] → Convert to ML Features
      ↓
[ML Model] → Predict Attack Type & Confidence
      ↓
[Alert Manager] → Create Alert if Confidence > Threshold
      ↓
[Notification Service] → Send Alerts
      ↓
[Attack Logger & IP Tracker] → Log and Track
      ↓
[Dashboard & API] → Display Results
```

## 🧪 Testing

### Test with Synthetic Data
The system includes synthetic data generation for testing without live network traffic:
```bash
python train_models.py  # Uses synthetic data if dataset unavailable
python main.py          # Starts with simulated traffic
```

### Test with Real Traffic
```bash
# Requires administrator/sudo access
sudo python main.py --interface eth0
```

### Test the API
```bash
# In another terminal, while NIDS is running
curl http://localhost:5000/api/health
curl http://localhost:5000/api/dashboard-data
```

## 📚 Model Training Details

The training process:

1. **Data Loading**: Downloads NSL-KDD dataset
2. **Cleaning**: Removes duplicates, handles missing values
3. **Encoding**: Converts categorical features to numerical
4. **Scaling**: Normalizes features using StandardScaler
5. **Splitting**: Divides data into train/test sets
6. **Training**: Trains Random Forest and SVM models
7. **Evaluation**: Calculates performance metrics
8. **Saving**: Persists models and preprocessors
9. **Comparison**: Selects best model based on accuracy

### Training Time
- Random Forest: ~1-2 minutes
- SVM: ~2-5 minutes
- Total: ~5-10 minutes (depending on hardware)

### Model Accuracy (NSL-KDD Dataset)
- Random Forest: ~98%
- SVM: ~96%
- Ensemble: ~99%

## 🐛 Troubleshooting

### Issue: Permission Denied (Packet Capture)
**Solution**: Run with administrator/sudo access
```bash
sudo python main.py
```

### Issue: Model Not Found
**Solution**: Train the model first
```bash
python train_models.py
```

### Issue: Dashboard Connection Error
**Solution**: Ensure API server is running on port 5000
```bash
# Terminal 1
python main.py --api

# Terminal 2
streamlit run dashboard/app.py
```

### Issue: ImportError: No module named 'scapy'
**Solution**: Install missing dependencies
```bash
pip install -r requirements.txt
```

### Issue: Out of Memory
**Solution**: Reduce PACKET_COUNT_LIMIT in config.py or use a machine with more RAM

## 📈 Performance Optimization

### For Better Detection Accuracy
1. Train with more data
2. Tune model hyperparameters
3. Increase ALERT_THRESHOLD for fewer false positives
4. Use ensemble models

### For Better Performance
1. Reduce PACKET_COUNT_LIMIT
2. Increase MONITORING_INTERVAL
3. Use Random Forest instead of SVM
4. Disable email notifications if not needed
5. Run on machine with more CPU cores

## 🔒 Security Considerations

1. **Credential Management**: Use environment variables for email passwords
2. **API Security**: Deploy behind authentication in production
3. **Network Access**: Restrict API access to trusted networks
4. **Log Files**: Secure log directory with appropriate permissions
5. **Model Updates**: Retrain models periodically with new attack patterns

## 🤝 Contributing

To extend the system:

1. **Add New Attack Types**: Expand ATTACK_TYPES in config.py
2. **Improve Feature Engineering**: Enhance feature_engineering.py
3. **Custom Models**: Add new model types in models.py
4. **Enhanced Visualization**: Extend dashboard/app.py
5. **Integration**: Connect with external systems via API

## 📜 License

This project is open-source and can be freely used and modified.

## 🔗 References

- [NSL-KDD Dataset](https://www.kaggle.com/hassan06/nslkdd)
- [Scikit-learn Documentation](https://scikit-learn.org/)
- [Scapy Documentation](https://scapy.readthedocs.io/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Flask Documentation](https://flask.palletsprojects.com/)

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section
2. Review log files in `logs/` directory
3. Test with synthetic data first
4. Verify all dependencies are installed

## 🎓 Educational Resource

This project is ideal for:
- Learning network security concepts
- Understanding ML applications in cybersecurity
- Studying intrusion detection systems
- Building production ML systems
- Real-time data processing and analysis

## 🚀 Future Enhancements

Potential improvements:
- [ ] Deep Learning models (LSTM, CNN)
- [ ] Distributed processing with Spark
- [ ] Integration with SIEM systems
- [ ] Anomaly detection algorithms
- [ ] Blockchain-based alert logging
- [ ] Multi-threaded packet processing
- [ ] Kubernetes deployment
- [ ] GraphQL API
- [ ] Advanced visualization with 3D graphs
- [ ] Auto-scaling alert thresholds

---

**Last Updated**: January 2024
**Version**: 1.0.0
**Status**: Production Ready

Built with ❤️ for cybersecurity and network monitoring
