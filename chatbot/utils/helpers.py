import re
from typing import Dict, Any, Optional, Tuple
from datetime import datetime

def format_response(response: Dict[str, Any]) -> str:
    """Format AI response for display"""
    if isinstance(response, dict):
        return response.get('text', 'No response available')
    return str(response)

def validate_coordinates(lat: float, lon: float) -> bool:
    """Validate coordinate ranges"""
    return -90 <= lat <= 90 and -180 <= lon <= 180

def extract_coordinates(text: str) -> Optional[Tuple[float, float]]:
    """Extract coordinates from text"""
    # Pattern for various coordinate formats
    patterns = [
        r'(\d+\.?\d*)[°\s]*[NS],?\s*(\d+\.?\d*)[°\s]*[EW]',
        r'(\d+\.?\d*),\s*(\d+\.?\d*)',
        r'lat[itude]*:?\s*(\d+\.?\d*).*lon[gitude]*:?\s*(\d+\.?\d*)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            lat, lon = float(match.group(1)), float(match.group(2))
            if validate_coordinates(lat, lon):
                return (lat, lon)
    
    return None

def parse_date_range(text: str) -> Optional[Tuple[str, str]]:
    """Parse date range from text"""
    # Simple date parsing - can be enhanced
    date_pattern = r'(\d{4}-\d{2}-\d{2})'
    dates = re.findall(date_pattern, text)
    
    if len(dates) >= 2:
        return (dates[0], dates[1])
    elif len(dates) == 1:
        return (dates[0], dates[0])
    
    return None

def format_number(value: float, decimals: int = 2) -> str:
    """Format number for display"""
    return f"{value:.{decimals}f}"

def get_parameter_unit(parameter: str) -> str:
    """Get unit for oceanographic parameter"""
    units = {
        'temperature': '°C',
        'salinity': 'PSU',
        'pressure': 'dbar',
        'depth': 'm',
        'oxygen': 'μmol/kg',
        'ph': '',
        'chlorophyll': 'mg/m³'
    }
    return units.get(parameter.lower(), '')

def create_summary_stats(data: list) -> Dict[str, float]:
    """Create summary statistics for data"""
    if not data:
        return {}
    
    numeric_data = [x for x in data if isinstance(x, (int, float))]
    if not numeric_data:
        return {}
    
    return {
        'count': len(numeric_data),
        'mean': sum(numeric_data) / len(numeric_data),
        'min': min(numeric_data),
        'max': max(numeric_data)
    }