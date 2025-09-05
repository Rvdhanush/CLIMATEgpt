"""
Start ClimateGPT Full Stack Application
Runs both FastAPI backend and React frontend
"""

import subprocess
import sys
import os
import time
import threading
import webbrowser
from pathlib import Path

def run_backend():
    """Run the FastAPI backend"""
    print("🚀 Starting ClimateGPT API server...")
    try:
        subprocess.run([sys.executable, "api_server.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Backend error: {e}")
    except KeyboardInterrupt:
        print("🛑 Backend stopped")

def run_frontend():
    """Run the React frontend"""
    print("🎨 Starting ClimateGPT frontend...")
    frontend_dir = Path("climate-gpt-frontend")
    
    if not frontend_dir.exists():
        print("❌ Frontend directory not found!")
        return
    
    try:
        os.chdir(frontend_dir)
        subprocess.run(["npm", "start"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Frontend error: {e}")
    except KeyboardInterrupt:
        print("🛑 Frontend stopped")

def main():
    print("🌍 ClimateGPT Full Stack Application")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("api_server.py").exists():
        print("❌ Please run this script from the ClimateGPT root directory")
        return
    
    # Start backend in a separate thread
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # Wait a moment for backend to start
    print("⏳ Waiting for backend to start...")
    time.sleep(3)
    
    # Open browser after a delay
    def open_browser():
        time.sleep(5)
        print("🌐 Opening browser...")
        webbrowser.open("http://localhost:3000")
    
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Start frontend (this will block)
    try:
        run_frontend()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down ClimateGPT...")
        print("✅ Application stopped")

if __name__ == "__main__":
    main()
