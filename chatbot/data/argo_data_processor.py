import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import glob
from datetime import datetime
import logging

class ArgoDataProcessor:
    """Process real ARGO CSV data files"""
    
    def __init__(self, data_directory: str = "."):
        self.data_directory = Path(data_directory)
        self.logger = logging.getLogger(__name__)
        self._data_cache = {}
        self._metadata_cache = None
        
    def load_all_profiles(self) -> pd.DataFrame:
        """Load all ARGO profile data from CSV files"""
        if 'all_profiles' in self._data_cache:
            return self._data_cache['all_profiles']
        
        csv_files = list(self.data_directory.glob("PR_PF_*.csv"))
        
        if not csv_files:
            self.logger.warning("No ARGO CSV files found")
            return pd.DataFrame()
        
        all_data = []
        
        # Load first 10 files for demo (to avoid memory issues)
        for csv_file in csv_files[:10]:
            try:
                df = pd.read_csv(csv_file)
                all_data.append(df)
            except Exception as e:
                self.logger.error(f"Error loading {csv_file}: {e}")
        
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            
            # Clean and standardize column names
            combined_df.columns = combined_df.columns.str.strip()
            
            # Convert date column
            if 'DATE (YYYY-MM-DDTHH:MI:SSZ)' in combined_df.columns:
                combined_df['DATE'] = pd.to_datetime(combined_df['DATE (YYYY-MM-DDTHH:MI:SSZ)'])
            
            # Rename columns for easier access
            column_mapping = {
                'PLATFORM_CODE': 'float_id',
                'LATITUDE (degree_north)': 'latitude',
                'LONGITUDE (degree_east)': 'longitude',
                'PRES (decibar)': 'pressure',
                'TEMP (degree_Celsius)': 'temperature',
                'PSAL (psu)': 'salinity'
            }
            
            for old_col, new_col in column_mapping.items():
                if old_col in combined_df.columns:
                    combined_df[new_col] = combined_df[old_col]
            
            # Calculate depth from pressure (approximate)
            if 'pressure' in combined_df.columns:
                combined_df['depth'] = combined_df['pressure'] * 1.02
            
            self._data_cache['all_profiles'] = combined_df
            return combined_df
        
        return pd.DataFrame()
    
    def get_metadata_summary(self) -> Dict:
        """Get summary statistics of the ARGO data"""
        if self._metadata_cache:
            return self._metadata_cache
        
        df = self.load_all_profiles()
        
        if df.empty:
            return {}
        
        metadata = {
            'total_profiles': len(df),
            'unique_floats': df['float_id'].nunique() if 'float_id' in df.columns else 0,
            'date_range': {
                'start': df['DATE'].min().strftime('%Y-%m-%d') if 'DATE' in df.columns else None,
                'end': df['DATE'].max().strftime('%Y-%m-%d') if 'DATE' in df.columns else None
            },
            'geographic_bounds': {
                'lat_min': df['latitude'].min() if 'latitude' in df.columns else None,
                'lat_max': df['latitude'].max() if 'latitude' in df.columns else None,
                'lon_min': df['longitude'].min() if 'longitude' in df.columns else None,
                'lon_max': df['longitude'].max() if 'longitude' in df.columns else None
            },
            'depth_range': {
                'min': df['depth'].min() if 'depth' in df.columns else None,
                'max': df['depth'].max() if 'depth' in df.columns else None
            },
            'parameters': {
                'temperature': {
                    'min': df['temperature'].min() if 'temperature' in df.columns else None,
                    'max': df['temperature'].max() if 'temperature' in df.columns else None,
                    'mean': df['temperature'].mean() if 'temperature' in df.columns else None
                },
                'salinity': {
                    'min': df['salinity'].min() if 'salinity' in df.columns else None,
                    'max': df['salinity'].max() if 'salinity' in df.columns else None,
                    'mean': df['salinity'].mean() if 'salinity' in df.columns else None
                } if 'salinity' in df.columns else None
            }
        }
        
        self._metadata_cache = metadata
        return metadata
    
    def query_by_location(self, lat_range: Tuple[float, float], 
                         lon_range: Tuple[float, float]) -> pd.DataFrame:
        """Query data by geographic location"""
        df = self.load_all_profiles()
        
        if df.empty or 'latitude' not in df.columns or 'longitude' not in df.columns:
            return pd.DataFrame()
        
        mask = (
            (df['latitude'] >= lat_range[0]) & (df['latitude'] <= lat_range[1]) &
            (df['longitude'] >= lon_range[0]) & (df['longitude'] <= lon_range[1])
        )
        
        return df[mask]
    
    def query_by_float_id(self, float_id: str) -> pd.DataFrame:
        """Query data for a specific float"""
        df = self.load_all_profiles()
        
        if df.empty or 'float_id' not in df.columns:
            return pd.DataFrame()
        
        # Convert float_id to int for comparison
        try:
            float_id_int = int(float_id)
            return df[df['float_id'] == float_id_int]
        except ValueError:
            return df[df['float_id'].astype(str) == float_id]
    
    def query_by_depth_range(self, depth_min: float, depth_max: float) -> pd.DataFrame:
        """Query data by depth range"""
        df = self.load_all_profiles()
        
        if df.empty or 'depth' not in df.columns:
            return pd.DataFrame()
        
        mask = (df['depth'] >= depth_min) & (df['depth'] <= depth_max)
        return df[mask]
    
    def get_temperature_profile(self, float_id: str, date: Optional[str] = None) -> pd.DataFrame:
        """Get temperature profile for a specific float"""
        df = self.query_by_float_id(float_id)
        
        if df.empty:
            return pd.DataFrame()
        
        if date and 'DATE' in df.columns:
            df['date_str'] = df['DATE'].dt.strftime('%Y-%m-%d')
            df = df[df['date_str'] == date]
        
        # Sort by depth for profile
        if 'depth' in df.columns:
            df = df.sort_values('depth')
        
        return df[['depth', 'temperature', 'pressure']].dropna()
    
    def get_salinity_profile(self, float_id: str, date: Optional[str] = None) -> pd.DataFrame:
        """Get salinity profile for a specific float"""
        df = self.query_by_float_id(float_id)
        
        if df.empty or 'salinity' not in df.columns:
            return pd.DataFrame()
        
        if date and 'DATE' in df.columns:
            df['date_str'] = df['DATE'].dt.strftime('%Y-%m-%d')
            df = df[df['date_str'] == date]
        
        # Sort by depth for profile
        if 'depth' in df.columns:
            df = df.sort_values('depth')
        
        return df[['depth', 'salinity', 'pressure']].dropna()
    
    def find_nearest_floats(self, target_lat: float, target_lon: float, 
                           num_floats: int = 5) -> List[Dict]:
        """Find nearest floats to a given location"""
        df = self.load_all_profiles()
        
        if df.empty or 'latitude' not in df.columns or 'longitude' not in df.columns:
            return []
        
        # Get unique float locations (latest position for each float)
        float_locations = df.groupby('float_id').agg({
            'latitude': 'last',
            'longitude': 'last',
            'DATE': 'last'
        }).reset_index()
        
        # Calculate distances (simple Euclidean for demo)
        float_locations['distance'] = np.sqrt(
            (float_locations['latitude'] - target_lat)**2 + 
            (float_locations['longitude'] - target_lon)**2
        )
        
        # Sort by distance and return top N
        nearest = float_locations.nsmallest(num_floats, 'distance')
        
        result = []
        for _, row in nearest.iterrows():
            result.append({
                'float_id': row['float_id'],
                'latitude': row['latitude'],
                'longitude': row['longitude'],
                'distance_degrees': row['distance'],
                'last_seen': row['DATE'].strftime('%Y-%m-%d') if pd.notna(row['DATE']) else 'Unknown'
            })
        
        return result
    
    def get_regional_summary(self, region_name: str) -> Dict:
        """Get summary for specific ocean regions"""
        region_bounds = {
            'arabian_sea': {'lat': (10, 25), 'lon': (50, 80)},
            'bay_of_bengal': {'lat': (5, 22), 'lon': (80, 100)},
            'indian_ocean': {'lat': (-40, 30), 'lon': (20, 120)},
            'equatorial': {'lat': (-10, 10), 'lon': (-180, 180)},
            'north_atlantic': {'lat': (30, 70), 'lon': (-80, 0)},
            'pacific': {'lat': (-60, 60), 'lon': (120, -60)}
        }
        
        region_name_lower = region_name.lower().replace(' ', '_')
        
        if region_name_lower not in region_bounds:
            return {'error': f'Region {region_name} not recognized'}
        
        bounds = region_bounds[region_name_lower]
        regional_data = self.query_by_location(bounds['lat'], bounds['lon'])
        
        if regional_data.empty:
            return {'error': f'No data found for region {region_name}'}
        
        summary = {
            'region': region_name,
            'total_measurements': len(regional_data),
            'unique_floats': regional_data['float_id'].nunique() if 'float_id' in regional_data.columns else 0,
            'temperature_stats': {
                'mean': regional_data['temperature'].mean() if 'temperature' in regional_data.columns else None,
                'min': regional_data['temperature'].min() if 'temperature' in regional_data.columns else None,
                'max': regional_data['temperature'].max() if 'temperature' in regional_data.columns else None
            },
            'salinity_stats': {
                'mean': regional_data['salinity'].mean() if 'salinity' in regional_data.columns else None,
                'min': regional_data['salinity'].min() if 'salinity' in regional_data.columns else None,
                'max': regional_data['salinity'].max() if 'salinity' in regional_data.columns else None
            } if 'salinity' in regional_data.columns else None,
            'depth_range': {
                'min': regional_data['depth'].min() if 'depth' in regional_data.columns else None,
                'max': regional_data['depth'].max() if 'depth' in regional_data.columns else None
            }
        }
        
        return summary