# NIDS Quick Reference Guide

## 🚀 Quick Start (5 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Train the model
python train_models.py

# 3. Start the system
python main.py --api

# 4. Open dashboard (new terminal)
streamlit run dashboard/app.py
```

## 📋 Commands Cheat Sheet

### Model Training
```bash
# Train models on NSL-KDD dataset
python train_models.py

# Train and start system
python main.py --train --api
```

### Running NIDS
```bash
# Start with API server
python main.py --api

# Start with specific network interface
python main.py --interface eth0

# Start with all features
python main.py --train --api --dashboard
```

### Dashboard
```bash
# Start Streamlit dashboard
streamlit run dashboard/app.py

# Dashboard URL: http://localhost:8501
```

### API Testing
```bash
# Health check
curl http://localhost:5000/api/health

# Get recent alerts
curl http://localhost:5000/api/alerts?limit=50

# Get traffic summary
curl http://localhost:5000/api/traffic-summary

# Get dashboard data
curl http://localhost:5000/api/dashboard-data

# Export alerts
curl http://localhost:5000/api/export/alerts > alerts.json

# Blacklist IP
curl -X POST http://localhost:5000/api/ip/192.168.1.100/blacklist

# Whitelist IP
curl -X POST http://localhost:5000/api/ip/192.168.1.1/whitelist
```

### Testing & Verification
```bash
# Test installation
python test_installation.py

# Check Python version
python --version

# List Python packages
pip list
```

## 🔧 Configuration Quick Tips

### Alert Sensitivity
Edit `config.py`:
```python
ALERT_THRESHOLD = 0.7      # Lower = more alerts
ALERT_COOLDOWN = 60        # Seconds between alerts
```

### Email Notifications
```python
ENABLE_EMAIL_ALERTS = True
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "app_password"
RECIPIENT_EMAILS = ["admin@example.com"]
```

### Model Performance
```python
N_ESTIMATORS = 100         # More trees = better but slower
MODEL_TYPE = 'random_forest'  # 'random_forest' or 'svm'
```

## 📊 API Endpoints Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/health` | GET | System health check |
| `/api/alerts` | GET | Get recent alerts |
| `/api/alerts/<ip>` | GET | Get alerts by IP |
| `/api/alert-summary` | GET | Alert statistics |
| `/api/traffic-summary` | GET | Traffic statistics |
| `/api/traffic/recent` | GET | Recent packets |
| `/api/traffic/flows` | GET | Flow analysis |
| `/api/traffic/suspicious` | GET | Suspicious flows |
| `/api/ip/<ip>` | GET | IP information |
| `/api/ip/<ip>/blacklist` | POST | Blacklist IP |
| `/api/ip/<ip>/whitelist` | POST | Whitelist IP |
| `/api/dashboard-data` | GET | Complete dashboard data |
| `/api/export/alerts` | GET | Export alerts as JSON |
| `/api/stats/summary` | GET | System statistics |

## 🎯 Attack Types Detected

- **DDoS**: Neptune, Smurf, Teardrop, Back, Land
- **User to Root**: Buffer Overflow, Loadmodule, Perl, Rootkit
- **Remote to Local**: FTP Write, Guess Password, IMAP, SQL Injection
- **Probing/Brute Force**: NMAP, Port Sweep, IP Sweep, Satan

## 📁 Important Files

| File | Purpose |
|------|---------|
| `config.py` | System configuration |
| `main.py` | Main entry point |
| `train_models.py` | Model training script |
| `requirements.txt` | Python dependencies |
| `README.md` | Full documentation |
| `setup.py` | Setup assistant |
| `test_installation.py` | Verification script |

## 📂 Directory Structure

```
NIDS/
├── src/              # Source modules
├── dashboard/        # Streamlit interface
├── data/             # Datasets (auto-created)
├── models/           # Trained models (auto-created)
├── logs/             # System logs (auto-created)
└── tests/            # Unit tests
```

## 🐛 Common Issues & Fixes

### No module named 'scapy'
```bash
pip install scapy
```

### Permission denied (packet capture)
```bash
sudo python main.py
```

### Model not found
```bash
python train_models.py
```

### Port already in use
```bash
# Change API_PORT in config.py
# Or kill existing process:
lsof -ti:5000 | xargs kill -9  # Port 5000
```

### Out of memory during training
```bash
# Edit config.py:
TRAIN_TEST_SPLIT = 0.1  # Use less data
```

## 🔒 Security Best Practices

1. **Use virtual environment**: `python -m venv venv`
2. **Secure credentials**: Use `.env` file for passwords
3. **Restrict API access**: Deploy behind firewall/proxy
4. **Monitor logs**: Check `logs/` directory regularly
5. **Update models**: Retrain periodically with new data

## 📊 Performance Metrics

Typical performance on NSL-KDD dataset:
- **Random Forest**: ~98% accuracy, Fast inference
- **SVM**: ~96% accuracy, Slower inference
- **Ensemble**: ~99% accuracy, Moderate speed

Training time: 5-10 minutes
Inference time: <1ms per packet

## 🎓 Learning Resources

- [Scikit-learn Docs](https://scikit-learn.org/stable/documentation.html)
- [Scapy Docs](https://scapy.readthedocs.io/)
- [Streamlit Docs](https://docs.streamlit.io/)
- [Flask Docs](https://flask.palletsprojects.com/)
- [NSL-KDD Dataset](https://www.kaggle.com/hassan06/nslkdd)

## 📞 Getting Help

1. Check README.md for detailed documentation
2. Review logs in `logs/` directory
3. Run `test_installation.py` to verify setup
4. Check GitHub issues for similar problems

## ⚡ Performance Tips

- Use Random Forest for speed
- Reduce PACKET_COUNT_LIMIT for lower memory usage
- Run on machine with multiple CPU cores
- Disable email alerts if not needed
- Increase MONITORING_INTERVAL for real-time systems

## 🚀 Next Steps

1. **Explore the code**: Understand the architecture
2. **Train on full dataset**: Download NSL-KDD for better accuracy
3. **Integrate with SIEM**: Connect to your security tools
4. **Customize alerts**: Add your notification channels
5. **Deploy to production**: Use Docker/Kubernetes

---

**Last Updated**: January 2024
**Version**: 1.0.0

For full documentation, see README.md
