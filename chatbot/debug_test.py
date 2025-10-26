#!/usr/bin/env python3
"""
Debug test for ARGO data processing
"""

from data.argo_data_processor import ArgoDataProcessor
import pandas as pd

def test_data_processor():
    """Test the ARGO data processor directly"""
    
    print("🔍 Testing ARGO Data Processor")
    print("=" * 40)
    
    try:
        # Initialize processor
        processor = ArgoDataProcessor()
        
        # Test loading data
        print("📊 Loading ARGO profiles...")
        df = processor.load_all_profiles()
        
        if df.empty:
            print("❌ No data loaded")
            return
        
        print(f"✅ Loaded {len(df)} records")
        print(f"📋 Columns: {list(df.columns)}")
        print(f"🎯 Unique floats: {df['float_id'].nunique() if 'float_id' in df.columns else 'N/A'}")
        
        # Show available floats
        if 'float_id' in df.columns:
            unique_floats = df['float_id'].unique()
            print(f"📋 Available floats: {list(unique_floats[:5])}...")  # Show first 5
        
        # Test specific float query
        print("\n🔍 Testing float 1901730...")
        float_data = processor.query_by_float_id('1901730')
        
        if not float_data.empty:
            print(f"✅ Found {len(float_data)} records for float 1901730")
            print(f"📅 Date range: {float_data['DATE'].min()} to {float_data['DATE'].max()}")
            print(f"🌡️ Temperature range: {float_data['temperature'].min():.2f}°C to {float_data['temperature'].max():.2f}°C")
            
            # Check specific date
            sept_11_data = float_data[float_data['DATE'].dt.strftime('%Y-%m-%d') == '2024-09-11']
            if not sept_11_data.empty:
                print(f"📍 Sept 11, 2024 data: {len(sept_11_data)} measurements")
                print(f"🌡️ Temperature at surface: {sept_11_data['temperature'].iloc[0]:.3f}°C")
            else:
                print("❌ No data for September 11, 2024")
        else:
            print("❌ No data found for float 1901730")
        
        # Test metadata
        print("\n📊 Testing metadata...")
        metadata = processor.get_metadata_summary()
        print(f"Metadata keys: {list(metadata.keys())}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_data_processor()