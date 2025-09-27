#!/usr/bin/env python3
"""
Startup script for Student Management System
"""

import subprocess
import sys
import os
import time
from pathlib import Path

def check_requirements():
    """Check if required packages are installed"""
    try:
        import fastapi
        import streamlit
        import pandas
        import numpy
        import sklearn
        import plotly
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please install requirements: pip install -r requirements.txt")
        return False

def setup_database():
    """Initialize database with sample data"""
    print("🗄️ Setting up database...")
    try:
        # Change to backend directory
        backend_dir = Path(__file__).parent / "backend"
        os.chdir(backend_dir)
        
        # Run database initialization
        result = subprocess.run([sys.executable, "init_db.py"], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Database initialized successfully")
        else:
            print(f"❌ Database initialization failed: {result.stderr}")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        return False

def start_backend():
    """Start the FastAPI backend server"""
    print("🚀 Starting backend server...")
    try:
        backend_dir = Path(__file__).parent / "backend"
        os.chdir(backend_dir)
        
        # Start FastAPI server
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000", 
            "--reload"
        ])
        
        print("✅ Backend server started on http://localhost:8000")
        print("📚 API documentation available at http://localhost:8000/docs")
        return process
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        return None

def start_frontend():
    """Start the Streamlit frontend"""
    print("🎨 Starting frontend...")
    try:
        frontend_dir = Path(__file__).parent / "frontend"
        os.chdir(frontend_dir)
        
        # Start Streamlit server
        process = subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ])
        
        print("✅ Frontend started on http://localhost:8501")
        return process
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")
        return None

def main():
    """Main startup function"""
    print("🎓 Student Management System Startup")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Setup database
    if not setup_database():
        sys.exit(1)
    
    # Start backend
    backend_process = start_backend()
    if not backend_process:
        sys.exit(1)
    
    # Wait a moment for backend to start
    print("⏳ Waiting for backend to initialize...")
    time.sleep(3)
    
    # Start frontend
    frontend_process = start_frontend()
    if not frontend_process:
        backend_process.terminate()
        sys.exit(1)
    
    print("\n🎉 System started successfully!")
    print("=" * 50)
    print("📊 Frontend: http://localhost:8501")
    print("🔧 Backend API: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/docs")
    print("\nDefault login credentials:")
    print("👨‍💼 Admin: admin / admin123")
    print("👨‍🏫 Faculty: prof_smith / faculty123")
    print("👨‍🎓 Student: student1 / student123")
    print("\nPress Ctrl+C to stop all services")
    
    try:
        # Wait for processes
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
        backend_process.terminate()
        frontend_process.terminate()
        print("✅ All services stopped")

if __name__ == "__main__":
    main()
