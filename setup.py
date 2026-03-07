"""
Quick Start Guide and Setup Script
Run this to prepare your NIDS environment
"""

import os
import sys
import subprocess
import platform

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80 + "\n")

def run_command(cmd, description):
    """Run a command and report status"""
    print(f"→ {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  ✓ {description} completed successfully")
            return True
        else:
            print(f"  ✗ {description} failed")
            print(f"  Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"  ✗ {description} failed: {e}")
        return False

def check_python_version():
    """Check Python version"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    print(f"Python Version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major == 3 and version.minor >= 8:
        print("✓ Python version is compatible\n")
        return True
    else:
        print("✗ Python 3.8+ is required\n")
        return False

def create_virtual_environment():
    """Create Python virtual environment"""
    print_header("Setting Up Virtual Environment")
    
    if os.path.exists("venv"):
        print("✓ Virtual environment already exists\n")
        return True
    
    os.system(f"{sys.executable} -m venv venv")
    print("✓ Virtual environment created\n")
    return True

def install_dependencies():
    """Install required packages"""
    print_header("Installing Dependencies")
    
    # Activate virtual environment
    if platform.system() == "Windows":
        activate_cmd = "venv\\Scripts\\activate.bat && "
    else:
        activate_cmd = "source venv/bin/activate && "
    
    # Install packages
    cmd = f"{activate_cmd}{sys.executable} -m pip install -r requirements.txt"
    
    return run_command(cmd, "Installing packages")

def verify_installation():
    """Verify installation"""
    print_header("Verifying Installation")
    
    required_packages = [
        'sklearn',
        'pandas',
        'numpy',
        'flask',
        'streamlit',
        'plotly'
    ]
    
    all_installed = True
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package} is installed")
        except ImportError:
            print(f"  ✗ {package} is NOT installed")
            all_installed = False
    
    print()
    return all_installed

def create_directories():
    """Create necessary directories"""
    print_header("Creating Directories")
    
    directories = ['data', 'models', 'logs']
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"  ✓ {directory}/ directory created")
    
    print()

def print_next_steps():
    """Print next steps"""
    print_header("Next Steps")
    
    print("""
1. TRAIN THE MODEL:
   python train_models.py
   
   This will:
   - Download the NSL-KDD dataset
   - Preprocess and feature engineer the data
   - Train Random Forest and SVM models
   - Evaluate performance
   - Save trained models

2. START THE NIDS SYSTEM:
   python main.py --api
   
   This will:
   - Load the trained model
   - Start monitoring network traffic
   - Start the API server
   - Listen for and log attacks

3. LAUNCH THE DASHBOARD:
   streamlit run dashboard/app.py
   
   This will open an interactive dashboard at http://localhost:8501
   where you can:
   - View real-time alerts and traffic
   - Analyze attack patterns
   - Manage IP blacklists/whitelists
   - Export logs and reports

4. TEST THE API:
   curl http://localhost:5000/api/health
   curl http://localhost:5000/api/dashboard-data

CONFIGURATION:
   - Edit config.py to customize settings
   - Adjust alert thresholds, enable email notifications, etc.

DOCUMENTATION:
   - Read README.md for detailed documentation
   - Check logs/ directory for any issues

TIPS:
   - Use --train flag to train model first: python main.py --train --api
   - Run with sudo if monitoring live network traffic (Linux/macOS)
   - Use synthetic data by not downloading the dataset
   - Check logs/nids_training.log for model performance

For more information, see README.md
    """)

def main():
    """Main setup function"""
    print("\n")
    print("█" * 80)
    print("█" + " " * 78 + "█")
    print("█" + "  Network Intrusion Detection System (NIDS) - Setup".center(78) + "█")
    print("█" + " " * 78 + "█")
    print("█" * 80)
    
    # Check Python version
    if not check_python_version():
        print("✗ Setup failed: Python 3.8+ is required")
        sys.exit(1)
    
    # Create virtual environment
    print("Note: You may need to activate the virtual environment manually:")
    if platform.system() == "Windows":
        print("  venv\\Scripts\\activate")
    else:
        print("  source venv/bin/activate")
    print()
    
    if not create_virtual_environment():
        print("✗ Failed to create virtual environment")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("✗ Failed to install dependencies")
        sys.exit(1)
    
    # Verify installation
    if not verify_installation():
        print("⚠ Some packages may be missing, but setup can continue")
    
    # Create directories
    create_directories()
    
    # Print next steps
    print_next_steps()
    
    print_header("Setup Complete!")
    print("""
✓ Environment is ready for NIDS operation

Remember to:
1. Activate virtual environment:
""")
    
    if platform.system() == "Windows":
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    
    print("""
2. Train the model:
   python train_models.py

3. Start the system:
   python main.py --api

Happy monitoring! 🛡️
    """)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✗ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Setup failed with error: {e}")
        sys.exit(1)
