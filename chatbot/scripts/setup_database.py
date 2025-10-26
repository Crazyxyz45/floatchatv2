#!/usr/bin/env python3
"""
Database setup script for FloatChat
Creates tables and initializes sample data
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from data.database import Base, ArgoProfile
from config.settings import settings
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

def create_sample_data():
    """Create sample ARGO data for testing"""
    np.random.seed(42)  # For reproducible data
    
    sample_data = []
    base_date = datetime(2023, 1, 1)
    
    # Create data for 10 floats
    for float_num in range(10):
        float_id = f"290{1000 + float_num}"
        
        # Each float has multiple profiles over time
        for cycle in range(20):
            # Simulate float drift
            base_lat = 15.0 + float_num * 2
            base_lon = 68.0 + float_num * 3
            
            lat = base_lat + np.random.normal(0, 0.5)
            lon = base_lon + np.random.normal(0, 0.5)
            
            profile_date = base_date + timedelta(days=cycle * 10)
            
            # Create depth profile (multiple measurements per cycle)
            for depth in [10, 50, 100, 200, 500, 1000]:
                temp = 28 - (depth * 0.02) + np.random.normal(0, 1)
                sal = 35 + np.random.normal(0, 0.5)
                pressure = depth * 1.02  # Approximate pressure
                
                sample_data.append({
                    'float_id': float_id,
                    'cycle_number': cycle,
                    'latitude': lat,
                    'longitude': lon,
                    'date': profile_date,
                    'temperature': temp,
                    'salinity': sal,
                    'pressure': pressure,
                    'depth': depth,
                    'oxygen': 200 + np.random.normal(0, 20),
                    'ph': 8.1 + np.random.normal(0, 0.1),
                    'chlorophyll': np.random.exponential(0.5),
                    'quality_flag': 'GOOD'
                })
    
    return sample_data

def setup_database():
    """Set up database with sample data"""
    try:
        print("🔧 Setting up FloatChat database...")
        
        # Create engine
        engine = create_engine(settings.database_url)
        
        # Create tables
        print("📊 Creating database tables...")
        Base.metadata.create_all(engine)
        
        # Insert sample data
        print("📝 Inserting sample ARGO data...")
        sample_data = create_sample_data()
        
        df = pd.DataFrame(sample_data)
        df.to_sql('argo_profiles', engine, if_exists='replace', index=False)
        
        print(f"✅ Successfully inserted {len(sample_data)} profile records")
        print("🌊 FloatChat database setup complete!")
        
        return True
        
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

if __name__ == "__main__":
    success = setup_database()
    sys.exit(0 if success else 1)