#!/usr/bin/env python3
"""
Complete setup script for Student Management System
This script will:
1. Install dependencies
2. Initialize database
3. Generate sample data
4. Train ML models
5. Start the system
"""

import subprocess
import sys
import os
import time
from pathlib import Path

def run_command(command, description, cwd=None):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} completed successfully")
            return True
        else:
            print(f"❌ {description} failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error during {description}: {e}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def install_dependencies():
    """Install required Python packages"""
    return run_command("pip install -r requirements.txt", "Installing dependencies")

def setup_database():
    """Initialize database with sample data"""
    backend_dir = Path(__file__).parent / "backend"
    return run_command("python init_db.py", "Setting up database", cwd=backend_dir)

def generate_ml_data():
    """Generate sample data for ML training"""
    return run_command("python generate_data.py", "Generating ML training data")

def train_ml_models():
    """Train machine learning models"""
    print("🤖 Training ML models...")
    
    # This would typically involve calling the ML training endpoints
    # For now, we'll just create the model directories
    os.makedirs("ml_models", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    
    print("✅ ML model directories created")
    return True

def create_directories():
    """Create necessary directories"""
    directories = [
        "ml_models",
        "data", 
        "logs",
        "uploads"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    print("✅ All directories created")
    return True

def main():
    """Main setup function"""
    print("🎓 Student Management System - Complete Setup")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Setup database
    if not setup_database():
        print("❌ Failed to setup database")
        sys.exit(1)
    
    # Generate ML data
    if not generate_ml_data():
        print("❌ Failed to generate ML data")
        sys.exit(1)
    
    # Train ML models
    if not train_ml_models():
        print("❌ Failed to train ML models")
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("=" * 60)
    print("📊 System is ready to use!")
    print("\nTo start the system, run:")
    print("python start_system.py")
    print("\nOr start individual components:")
    print("Backend:  cd backend && uvicorn app.main:app --reload")
    print("Frontend: cd frontend && streamlit run app.py")
    print("\nDefault login credentials:")
    print("👨‍💼 Admin: admin / admin123")
    print("👨‍🏫 Faculty: prof_smith / faculty123")
    print("👨‍🎓 Student: student1 / student123")

if __name__ == "__main__":
    main()
