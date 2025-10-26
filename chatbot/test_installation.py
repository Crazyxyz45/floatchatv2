#!/usr/bin/env python3
"""
FloatChat Installation Test
Verify that all components are working correctly
"""

import sys
import importlib
from pathlib import Path

def test_imports():
    """Test if all required packages can be imported"""
    required_packages = [
        'streamlit',
        'pandas',
        'numpy',
        'plotly',
        'openai',
        'sqlalchemy',
        'xarray',
        'netCDF4',
        'sentence_transformers',
        'faiss'
    ]
    
    print("🧪 Testing package imports...")
    failed_imports = []
    
    for package in required_packages:
        try:
            if package == 'faiss':
                importlib.import_module('faiss')
            elif package == 'netCDF4':
                importlib.import_module('netCDF4')
            else:
                importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError as e:
            print(f"❌ {package}: {e}")
            failed_imports.append(package)
    
    return len(failed_imports) == 0, failed_imports

def test_file_structure():
    """Test if all required files exist"""
    required_files = [
        'app.py',
        'requirements.txt',
        '.env.example',
        'config/settings.py',
        'models/chat_engine.py',
        'data/database.py',
        'utils/query_parser.py',
        'visualizations/plots.py'
    ]
    
    print("\n📁 Testing file structure...")
    missing_files = []
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            missing_files.append(file_path)
    
    return len(missing_files) == 0, missing_files

def test_configuration():
    """Test configuration loading"""
    print("\n⚙️  Testing configuration...")
    
    try:
        from config.settings import settings
        print(f"✅ Configuration loaded")
        print(f"   - Data path: {settings.argo_data_path}")
        print(f"   - Database URL: {settings.database_url}")
        return True
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_components():
    """Test core components"""
    print("\n🔧 Testing core components...")
    
    try:
        # Test chat engine
        from models.chat_engine import ChatEngine
        chat_engine = ChatEngine()
        print("✅ Chat engine initialized")
        
        # Test database manager
        from data.database import DatabaseManager
        db_manager = DatabaseManager()
        print("✅ Database manager initialized")
        
        # Test query parser
        from utils.query_parser import QueryParser
        parser = QueryParser()
        result = parser.parse("Show temperature data")
        print("✅ Query parser working")
        
        # Test plotter
        from visualizations.plots import ArgoPlotter
        plotter = ArgoPlotter()
        print("✅ Visualization plotter initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Component test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🌊 FloatChat Installation Test")
    print("=" * 50)
    
    all_passed = True
    
    # Test imports
    imports_ok, failed_imports = test_imports()
    if not imports_ok:
        print(f"\n⚠️  Failed imports: {', '.join(failed_imports)}")
        print("💡 Run: pip install -r requirements.txt")
        all_passed = False
    
    # Test file structure
    files_ok, missing_files = test_file_structure()
    if not files_ok:
        print(f"\n⚠️  Missing files: {', '.join(missing_files)}")
        all_passed = False
    
    # Test configuration
    config_ok = test_configuration()
    if not config_ok:
        all_passed = False
    
    # Test components (only if imports are OK)
    if imports_ok:
        components_ok = test_components()
        if not components_ok:
            all_passed = False
    
    # Final result
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! FloatChat is ready to run.")
        print("🚀 Start the application with: python run.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        print("💡 Try running: python setup.py")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)