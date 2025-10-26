import xarray as xr
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional
import logging
from datetime import datetime

from config.settings import settings

class NetCDFProcessor:
    """Processes ARGO NetCDF files and converts to structured format"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.processed_files = set()
    
    def process_argo_file(self, file_path: str) -> Optional[pd.DataFrame]:
        """Process a single ARGO NetCDF file"""
        try:
            # Open NetCDF file
            ds = xr.open_dataset(file_path)
            
            # Extract key variables
            data = {
                'float_id': self._extract_float_id(ds),
                'cycle_number': ds.CYCLE_NUMBER.values if 'CYCLE_NUMBER' in ds else None,
                'latitude': ds.LATITUDE.values if 'LATITUDE' in ds else None,
                'longitude': ds.LONGITUDE.values if 'LONGITUDE' in ds else None,
                'juld': ds.JULD.values if 'JULD' in ds else None,
                'pres': ds.PRES.values if 'PRES' in ds else None,
                'temp': ds.TEMP.values if 'TEMP' in ds else None,
                'psal': ds.PSAL.values if 'PSAL' in ds else None,
            }
            
            # Add BGC parameters if available
            bgc_params = ['DOXY', 'PH_IN_SITU_TOTAL', 'CHLA']
            for param in bgc_params:
                if param in ds:
                    data[param.lower()] = ds[param].values
            
            # Convert to DataFrame
            df = self._create_dataframe(data)
            
            ds.close()
            return df
            
        except Exception as e:
            self.logger.error(f"Error processing {file_path}: {e}")
            return None
    
    def _extract_float_id(self, ds: xr.Dataset) -> str:
        """Extract float ID from dataset"""
        if 'PLATFORM_NUMBER' in ds:
            return str(ds.PLATFORM_NUMBER.values[0])
        elif 'WMO_INST_TYPE' in ds.attrs:
            return str(ds.attrs['WMO_INST_TYPE'])
        else:
            return "UNKNOWN"
    
    def _create_dataframe(self, data: Dict) -> pd.DataFrame:
        """Create structured DataFrame from extracted data"""
        records = []
        
        # Handle multi-dimensional data
        n_profiles = len(data.get('cycle_number', [1]))
        
        for i in range(n_profiles):
            base_record = {
                'float_id': data['float_id'],
                'cycle_number': data['cycle_number'][i] if data['cycle_number'] is not None else i,
                'latitude': data['latitude'][i] if data['latitude'] is not None else None,
                'longitude': data['longitude'][i] if data['longitude'] is not None else None,
                'date': self._convert_julian_date(data['juld'][i]) if data['juld'] is not None else None,
            }
            
            # Handle depth profiles
            if data.get('pres') is not None:
                pressures = data['pres'][i] if data['pres'].ndim > 1 else data['pres']
                temps = data['temp'][i] if data['temp'] is not None and data['temp'].ndim > 1 else data['temp']
                sals = data['psal'][i] if data['psal'] is not None and data['psal'].ndim > 1 else data['psal']
                
                for j, pres in enumerate(pressures):
                    if not np.isnan(pres):
                        record = base_record.copy()
                        record.update({
                            'pressure': float(pres),
                            'depth': self._pressure_to_depth(pres),
                            'temperature': float(temps[j]) if temps is not None and j < len(temps) and not np.isnan(temps[j]) else None,
                            'salinity': float(sals[j]) if sals is not None and j < len(sals) and not np.isnan(sals[j]) else None,
                        })
                        records.append(record)
        
        return pd.DataFrame(records)
    
    def _convert_julian_date(self, julian_day: float) -> Optional[datetime]:
        """Convert Julian day to datetime"""
        try:
            # ARGO uses days since 1950-01-01
            reference_date = datetime(1950, 1, 1)
            return reference_date + pd.Timedelta(days=julian_day)
        except:
            return None
    
    def _pressure_to_depth(self, pressure: float) -> float:
        """Convert pressure to depth using simple approximation"""
        # Simple approximation: 1 dbar ≈ 1 meter
        return pressure * 1.02
    
    def batch_process_directory(self, directory_path: str) -> List[pd.DataFrame]:
        """Process all NetCDF files in a directory"""
        directory = Path(directory_path)
        processed_data = []
        
        for nc_file in directory.glob("*.nc"):
            self.logger.info(f"Processing {nc_file.name}")
            df = self.process_argo_file(str(nc_file))
            if df is not None:
                processed_data.append(df)
        
        return processed_data