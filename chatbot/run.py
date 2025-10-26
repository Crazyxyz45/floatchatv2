#!/usr/bin/env python3
"""
FloatChat Runner Script
Simple script to start the FloatChat application
"""

import subprocess
import sys
import os
from pathlib import Path

def check_setup():
    """Check if the environment is properly set up"""
    if not Path("requirements.txt").exists():
        print("❌ requirements.txt not found. Are you in the correct directory?")
        return False
    
    if not Path(".env").exists():
        print("⚠️  .env file not found. Creating from template...")
        if Path(".env.example").exists():
            if sys.platform == "win32":
                os.system("copy .env.example .env")
            else:
                os.system("cp .env.example .env")
            print("✅ Created .env file. Please add your API keys.")
        else:
            print("❌ .env.example not found")
            return False
    
    return True

def run_streamlit():
    """Run the Streamlit application"""
    try:
        print("🌊 Starting FloatChat...")
        print("🚀 Opening http://localhost:8501")
        print("💡 Press Ctrl+C to stop the application")
        print("-" * 50)
        
        # Run streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port=8501",
            "--server.address=localhost",
            "--browser.gatherUsageStats=false"
        ], check=True)
        
    except KeyboardInterrupt:
        print("\n👋 FloatChat stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running Streamlit: {e}")
        print("💡 Try running: pip install -r requirements.txt")
    except FileNotFoundError:
        print("❌ Streamlit not found. Please install requirements:")
        print("pip install -r requirements.txt")

def main():
    """Main function"""
    print("🌊 FloatChat - ARGO Ocean Data Explorer")
    print("=" * 50)
    
    if not check_setup():
        print("\n🔧 Please run setup.py first:")
        print("python setup.py")
        return
    
    run_streamlit()

if __name__ == "__main__":
    main()