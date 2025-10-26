import requests
import json
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import logging

class ArgovisClient:
    """
    Professional Argovis API client for ocean data access
    """
    
    def __init__(self, api_key: str = "7b22aad973cc41a0bcf64bbbf80a09cf975d8bed"):
        self.api_key = api_key
        self.base_url = "https://argovis-api.colorado.edu"
        self.headers = {
            "x-argokey": self.api_key,
            "Content-Type": "application/json"
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
    def search_profiles(self, 
                       startDate: str = None, 
                       endDate: str = None,
                       polygon: List[List[float]] = None,
                       platform: List[str] = None,
                       limit: int = 100) -> Dict[str, Any]:
        """
        Search for ARGO profiles with various filters
        """
        try:
            url = f"{self.base_url}/argo"
            params = {}
            
            if startDate:
                params['startDate'] = startDate
            if endDate:
                params['endDate'] = endDate
            if polygon:
                params['polygon'] = json.dumps(polygon)
            if platform:
                params['platform'] = platform
            if limit:
                params['limit'] = limit
                
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            return {
                'success': True,
                'data': response.json(),
                'count': len(response.json()) if response.json() else 0
            }
            
        except Exception as e:
            logging.error(f"Error searching profiles: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'data': []
            }
    
    def get_profile_data(self, profile_id: str) -> Dict[str, Any]:
        """
        Get detailed data for a specific profile
        """
        try:
            url = f"{self.base_url}/argo/{profile_id}"
            response = self.session.get(url)
            response.raise_for_status()
            
            return {
                'success': True,
                'data': response.json()
            }
            
        except Exception as e:
            logging.error(f"Error getting profile data: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'data': None
            }
    
    def search_by_region(self, 
                        lat_min: float, lat_max: float,
                        lon_min: float, lon_max: float,
                        start_date: str = None,
                        end_date: str = None,
                        limit: int = 50) -> Dict[str, Any]:
        """
        Search profiles by geographic region
        """
        # Create polygon for the region
        polygon = [
            [lon_min, lat_min],
            [lon_max, lat_min], 
            [lon_max, lat_max],
            [lon_min, lat_max],
            [lon_min, lat_min]
        ]
        
        return self.search_profiles(
            startDate=start_date,
            endDate=end_date,
            polygon=polygon,
            limit=limit
        )
    
    def get_recent_data(self, days: int = 30, limit: int = 100) -> Dict[str, Any]:
        """
        Get recent ocean data from the last N days
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        return self.search_profiles(
            startDate=start_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
            endDate=end_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
            limit=limit
        )
    
    def search_by_platform(self, platform_id: str, limit: int = 50) -> Dict[str, Any]:
        """
        Search profiles by specific platform/float ID
        """
        return self.search_profiles(platform=[platform_id], limit=limit)
    
    def get_temperature_data(self, 
                           lat_min: float, lat_max: float,
                           lon_min: float, lon_max: float,
                           depth_min: float = 0,
                           depth_max: float = 2000) -> Dict[str, Any]:
        """
        Get temperature data for a specific region and depth range
        """
        try:
            profiles = self.search_by_region(lat_min, lat_max, lon_min, lon_max)
            
            if not profiles['success']:
                return profiles
            
            temperature_data = []
            for profile in profiles['data']:
                if 'measurements' in profile:
                    for measurement in profile['measurements']:
                        if (depth_min <= measurement.get('pres', 0) <= depth_max and 
                            'temp' in measurement):
                            temperature_data.append({
                                'profile_id': profile.get('_id'),
                                'lat': profile.get('lat'),
                                'lon': profile.get('lon'),
                                'date': profile.get('date'),
                                'depth': measurement.get('pres'),
                                'temperature': measurement.get('temp'),
                                'platform': profile.get('platform')
                            })
            
            return {
                'success': True,
                'data': temperature_data,
                'count': len(temperature_data)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'data': []
            }
    
    def get_salinity_data(self, 
                         lat_min: float, lat_max: float,
                         lon_min: float, lon_max: float,
                         depth_min: float = 0,
                         depth_max: float = 2000) -> Dict[str, Any]:
        """
        Get salinity data for a specific region and depth range
        """
        try:
            profiles = self.search_by_region(lat_min, lat_max, lon_min, lon_max)
            
            if not profiles['success']:
                return profiles
            
            salinity_data = []
            for profile in profiles['data']:
                if 'measurements' in profile:
                    for measurement in profile['measurements']:
                        if (depth_min <= measurement.get('pres', 0) <= depth_max and 
                            'psal' in measurement):
                            salinity_data.append({
                                'profile_id': profile.get('_id'),
                                'lat': profile.get('lat'),
                                'lon': profile.get('lon'),
                                'date': profile.get('date'),
                                'depth': measurement.get('pres'),
                                'salinity': measurement.get('psal'),
                                'platform': profile.get('platform')
                            })
            
            return {
                'success': True,
                'data': salinity_data,
                'count': len(salinity_data)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'data': []
            }
    
    def analyze_ocean_conditions(self, 
                                lat: float, lon: float, 
                                radius: float = 2.0) -> Dict[str, Any]:
        """
        Analyze ocean conditions around a specific location
        """
        try:
            # Search in a box around the location
            lat_min, lat_max = lat - radius, lat + radius
            lon_min, lon_max = lon - radius, lon + radius
            
            profiles = self.search_by_region(lat_min, lat_max, lon_min, lon_max, limit=100)
            
            if not profiles['success'] or not profiles['data']:
                return {
                    'success': False,
                    'error': 'No data found for this location',
                    'data': None
                }
            
            # Analyze the data
            analysis = {
                'location': {'lat': lat, 'lon': lon},
                'profiles_found': len(profiles['data']),
                'platforms': list(set([p.get('platform') for p in profiles['data'] if p.get('platform')])),
                'date_range': {
                    'earliest': min([p.get('date') for p in profiles['data'] if p.get('date')]),
                    'latest': max([p.get('date') for p in profiles['data'] if p.get('date')])
                },
                'depth_stats': {},
                'temperature_stats': {},
                'salinity_stats': {}
            }
            
            # Calculate statistics
            all_temps = []
            all_salinities = []
            all_depths = []
            
            for profile in profiles['data']:
                if 'measurements' in profile:
                    for measurement in profile['measurements']:
                        if 'temp' in measurement:
                            all_temps.append(measurement['temp'])
                        if 'psal' in measurement:
                            all_salinities.append(measurement['psal'])
                        if 'pres' in measurement:
                            all_depths.append(measurement['pres'])
            
            if all_temps:
                analysis['temperature_stats'] = {
                    'min': min(all_temps),
                    'max': max(all_temps),
                    'avg': sum(all_temps) / len(all_temps),
                    'count': len(all_temps)
                }
            
            if all_salinities:
                analysis['salinity_stats'] = {
                    'min': min(all_salinities),
                    'max': max(all_salinities),
                    'avg': sum(all_salinities) / len(all_salinities),
                    'count': len(all_salinities)
                }
            
            if all_depths:
                analysis['depth_stats'] = {
                    'min': min(all_depths),
                    'max': max(all_depths),
                    'avg': sum(all_depths) / len(all_depths),
                    'count': len(all_depths)
                }
            
            return {
                'success': True,
                'data': analysis
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'data': None
            }