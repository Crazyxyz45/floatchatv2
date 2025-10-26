#!/usr/bin/env python3
"""
Download sample ARGO data for testing
This script downloads a few sample files from the ARGO repository
"""

import requests
import os
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import settings

def download_file(url: str, local_path: str) -> bool:
    """Download file from URL"""
    try:
        print(f"Downloading {url}...")
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        
        with open(local_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✅ Downloaded to {local_path}")
        return True
        
    except Exception as e:
        print(f"❌ Error downloading {url}: {e}")
        return False

def download_sample_data():
    """Download sample ARGO data files"""
    print("🌊 Downloading sample ARGO data...")
    
    # Sample ARGO files (these are example URLs - replace with actual ones)
    sample_files = [
        {
            'url': 'https://data-argo.ifremer.fr/dac/coriolis/2901623/profiles/R2901623_001.nc',
            'local_path': os.path.join(settings.argo_data_path, 'R2901623_001.nc')
        },
        {
            'url': 'https://data-argo.ifremer.fr/dac/coriolis/2901623/profiles/R2901623_002.nc',
            'local_path': os.path.join(settings.argo_data_path, 'R2901623_002.nc')
        }
    ]
    
    success_count = 0
    
    for file_info in sample_files:
        if download_file(file_info['url'], file_info['local_path']):
            success_count += 1
    
    print(f"📊 Downloaded {success_count}/{len(sample_files)} files successfully")
    
    if success_count == 0:
        print("⚠️  No files downloaded. Creating sample NetCDF files instead...")
        create_sample_netcdf_files()

def create_sample_netcdf_files():
    """Create sample NetCDF files for testing when download fails"""
    try:
        import xarray as xr
        import numpy as np
        from datetime import datetime, timedelta
        
        print("📝 Creating sample NetCDF files...")
        
        # Create sample data
        n_levels = 50
        n_profiles = 5
        
        for i in range(2):
            # Sample data
            data = {
                'PLATFORM_NUMBER': f'290162{i+3}',
                'CYCLE_NUMBER': np.arange(n_profiles),
                'LATITUDE': np.full(n_profiles, 15.0 + i),
                'LONGITUDE': np.full(n_profiles, 68.0 + i),
                'JULD': np.arange(n_profiles) * 10,  # Days since reference
                'PRES': np.tile(np.linspace(0, 1000, n_levels), (n_profiles, 1)),
                'TEMP': np.random.normal(25, 5, (n_profiles, n_levels)),
                'PSAL': np.random.normal(35, 2, (n_profiles, n_levels)),
            }
            
            # Create xarray dataset
            ds = xr.Dataset({
                'PRES': (['N_PROF', 'N_LEVELS'], data['PRES']),
                'TEMP': (['N_PROF', 'N_LEVELS'], data['TEMP']),
                'PSAL': (['N_PROF', 'N_LEVELS'], data['PSAL']),
                'LATITUDE': (['N_PROF'], data['LATITUDE']),
                'LONGITUDE': (['N_PROF'], data['LONGITUDE']),
                'JULD': (['N_PROF'], data['JULD']),
                'CYCLE_NUMBER': (['N_PROF'], data['CYCLE_NUMBER']),
            })
            
            # Add attributes
            ds.attrs['platform_number'] = data['PLATFORM_NUMBER']
            ds.attrs['institution'] = 'Sample Institution'
            
            # Save file
            filename = f"sample_argo_{i+1}.nc"
            filepath = os.path.join(settings.argo_data_path, filename)
            ds.to_netcdf(filepath)
            
            print(f"✅ Created {filepath}")
        
        print("🎉 Sample NetCDF files created successfully!")
        
    except ImportError:
        print("❌ xarray not available. Cannot create sample files.")
    except Exception as e:
        print(f"❌ Error creating sample files: {e}")

if __name__ == "__main__":
    download_sample_data()