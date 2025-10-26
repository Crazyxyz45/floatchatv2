import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta

class QueryParser:
    """Parses natural language queries for ARGO data"""
    
    def __init__(self):
        self.parameter_keywords = {
            'temperature': ['temperature', 'temp', 'thermal'],
            'salinity': ['salinity', 'salt', 'sal'],
            'pressure': ['pressure', 'press'],
            'oxygen': ['oxygen', 'o2', 'dissolved oxygen'],
            'ph': ['ph', 'acidity', 'alkalinity'],
            'chlorophyll': ['chlorophyll', 'chl', 'phytoplankton'],
            'bgc': ['bgc', 'biogeochemical', 'bio-geo-chemical']
        }
        
        self.location_keywords = {
            'arabian_sea': ['arabian sea', 'arabian'],
            'indian_ocean': ['indian ocean', 'indian'],
            'equator': ['equator', 'equatorial'],
            'bay_of_bengal': ['bay of bengal', 'bengal'],
            'pacific': ['pacific', 'pacific ocean'],
            'atlantic': ['atlantic', 'atlantic ocean']
        }
    
    def parse(self, query: str) -> Dict:
        """Parse natural language query into structured format"""
        query_lower = query.lower()
        
        result = {
            'original_query': query,
            'parameters': self._extract_parameters(query_lower),
            'location': self._extract_location(query_lower),
            'coordinates': self._extract_coordinates(query),
            'time_range': self._extract_time_range(query_lower),
            'depth_range': self._extract_depth_range(query_lower),
            'comparison': self._detect_comparison(query_lower),
            'requires_data': self._requires_data_query(query_lower),
            'query_type': self._classify_query_type(query_lower)
        }
        
        return result
    
    def _extract_parameters(self, query: str) -> List[str]:
        """Extract oceanographic parameters from query"""
        found_params = []
        
        for param, keywords in self.parameter_keywords.items():
            if any(keyword in query for keyword in keywords):
                found_params.append(param)
        
        return found_params
    
    def _extract_location(self, query: str) -> Optional[str]:
        """Extract geographic location from query"""
        for location, keywords in self.location_keywords.items():
            if any(keyword in query for keyword in keywords):
                return location.replace('_', ' ').title()
        
        return None
    
    def _extract_coordinates(self, query: str) -> Optional[Tuple[float, float]]:
        """Extract coordinates from query"""
        # Pattern for coordinates like "15°N, 68°E" or "15.5, 68.2"
        coord_pattern = r'(\d+\.?\d*)[°\s]*[NS]?,?\s*(\d+\.?\d*)[°\s]*[EW]?'
        match = re.search(coord_pattern, query)
        
        if match:
            lat, lon = float(match.group(1)), float(match.group(2))
            return (lat, lon)
        
        return None    

    def _extract_time_range(self, query: str) -> Optional[Dict]:
        """Extract time range from query"""
        # Month patterns
        months = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12,
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'jun': 6,
            'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
        }
        
        # Year pattern
        year_match = re.search(r'\b(20\d{2})\b', query)
        year = int(year_match.group(1)) if year_match else datetime.now().year
        
        # Month pattern
        for month_name, month_num in months.items():
            if month_name in query:
                return {
                    'start_date': f'{year}-{month_num:02d}-01',
                    'end_date': f'{year}-{month_num:02d}-28',
                    'type': 'month'
                }
        
        # Relative time patterns
        if 'last 6 months' in query:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=180)
            return {
                'start_date': start_date.strftime('%Y-%m-%d'),
                'end_date': end_date.strftime('%Y-%m-%d'),
                'type': 'relative'
            }
        
        return None
    
    def _extract_depth_range(self, query: str) -> Optional[Tuple[float, float]]:
        """Extract depth range from query"""
        # Pattern for depth like "100m", "at 50 meters"
        depth_pattern = r'(\d+\.?\d*)\s*m(?:eters?)?'
        matches = re.findall(depth_pattern, query)
        
        if matches:
            depths = [float(d) for d in matches]
            if len(depths) == 1:
                return (depths[0] - 10, depths[0] + 10)  # ±10m range
            else:
                return (min(depths), max(depths))
        
        return None
    
    def _detect_comparison(self, query: str) -> bool:
        """Detect if query involves comparison"""
        comparison_words = ['compare', 'vs', 'versus', 'difference', 'between']
        return any(word in query for word in comparison_words)
    
    def _requires_data_query(self, query: str) -> bool:
        """Determine if query requires database access"""
        data_keywords = ['show', 'find', 'get', 'display', 'plot', 'graph', 'data']
        return any(keyword in query for keyword in data_keywords)
    
    def _classify_query_type(self, query: str) -> str:
        """Classify the type of query"""
        if 'profile' in query:
            return 'profile'
        elif 'trajectory' in query or 'path' in query:
            return 'trajectory'
        elif 'map' in query or 'location' in query:
            return 'spatial'
        elif 'time' in query or 'trend' in query:
            return 'temporal'
        elif self._detect_comparison(query):
            return 'comparison'
        else:
            return 'general'