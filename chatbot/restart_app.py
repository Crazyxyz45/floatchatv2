#!/usr/bin/env python3
"""
Restart FloatChat Application
Kills existing Streamlit processes and starts fresh
"""

import subprocess
import sys
import time
import os

def kill_streamlit_processes():
    """Kill existing Streamlit processes"""
    try:
        if sys.platform == "win32":
            # Windows
            subprocess.run(["taskkill", "/f", "/im", "streamlit.exe"], 
                         capture_output=True, check=False)
            subprocess.run(["taskkill", "/f", "/im", "python.exe"], 
                         capture_output=True, check=False)
        else:
            # Unix/Linux/Mac
            subprocess.run(["pkill", "-f", "streamlit"], 
                         capture_output=True, check=False)
    except Exception as e:
        print(f"Note: {e}")

def start_streamlit():
    """Start Streamlit application"""
    try:
        print("🌊 Starting FloatChat...")
        print("🚀 Opening http://localhost:8503")
        print("💡 Press Ctrl+C to stop the application")
        print("-" * 50)
        
        # Start Streamlit on port 8503
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port=8503",
            "--server.address=0.0.0.0",
            "--browser.gatherUsageStats=false",
            "--server.headless=true"
        ])
        
    except KeyboardInterrupt:
        print("\n👋 FloatChat stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Main function"""
    print("🔄 Restarting FloatChat...")
    
    # Kill existing processes
    kill_streamlit_processes()
    time.sleep(2)
    
    # Start fresh
    start_streamlit()

if __name__ == "__main__":
    main()