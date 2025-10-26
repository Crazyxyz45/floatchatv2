import requests
from typing import Dict, Any, Optional, List
import json
import re
from datetime import datetime

from config.settings import settings
from data.database import DatabaseManager
from data.argo_data_processor import ArgoDataProcessor
from utils.query_parser import QueryParser
from utils.helpers import extract_coordinates, parse_date_range

class ChatEngine:
    """AI-powered chat engine for ARGO data queries"""
    
    def __init__(self):
        self.api_key = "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"
        self.base_url = "https://openrouter.ai/api/v1"
        self.model = "mistralai/mistral-7b-instruct"
        self.db_manager = DatabaseManager()
        self.query_parser = QueryParser()
        self.argo_processor = ArgoDataProcessor()
        
        # Load ARGO data metadata for context
        self.argo_metadata = self.argo_processor.get_metadata_summary()
        
        # System prompt for ARGO data context with real data info
        self.system_prompt = f"""
        You are FloatChat, an AI assistant specialized in ARGO oceanographic data analysis.
        
        You have access to real ARGO float data with the following characteristics:
        - Total profiles: {self.argo_metadata.get('total_profiles', 'Loading...')}
        - Unique floats: {self.argo_metadata.get('unique_floats', 'Loading...')}
        - Date range: {self.argo_metadata.get('date_range', {}).get('start', 'N/A')} to {self.argo_metadata.get('date_range', {}).get('end', 'N/A')}
        - Geographic coverage: Lat {self.argo_metadata.get('geographic_bounds', {}).get('lat_min', 'N/A')}° to {self.argo_metadata.get('geographic_bounds', {}).get('lat_max', 'N/A')}°, Lon {self.argo_metadata.get('geographic_bounds', {}).get('lon_min', 'N/A')}° to {self.argo_metadata.get('geographic_bounds', {}).get('lon_max', 'N/A')}°
        - Depth range: {self.argo_metadata.get('depth_range', {}).get('min', 'N/A')}m to {self.argo_metadata.get('depth_range', {}).get('max', 'N/A')}m
        - Temperature range: {self.argo_metadata.get('parameters', {}).get('temperature', {}).get('min', 'N/A')}°C to {self.argo_metadata.get('parameters', {}).get('temperature', {}).get('max', 'N/A')}°C
        
        You can help users:
        - Query specific float data by ID
        - Find floats near specific coordinates
        - Analyze temperature and salinity profiles
        - Compare data across different regions
        - Provide oceanographic insights based on real measurements
        
        Always provide specific, data-driven responses using the actual ARGO measurements available.
        """
    
    def set_api_key(self, api_key: str):
        """Set Mistral API key"""
        self.api_key = api_key
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        """Process user query and return structured response"""
        try:
            # Parse query for structured information
            parsed_query = self.query_parser.parse(user_query)
            
            # Execute database query to get real data first
            data_results = self._execute_data_query(parsed_query)
            
            # Generate AI response based on data
            if data_results and isinstance(data_results, dict):
                if data_results.get('error'):
                    ai_response = self._generate_data_response(data_results, user_query)
                else:
                    # Try AI response with data context
                    enhanced_prompt = f"""
                    User Query: {user_query}
                    
                    Real ARGO Data Results: {json.dumps(data_results, indent=2, default=str)}
                    
                    Based on this EXACT data from the ARGO dataset, provide a precise, factual response. 
                    Include specific numbers, measurements, and details from the data.
                    Be conversational but accurate.
                    """
                    
                    if self.api_key:
                        ai_response = self._get_ai_response_with_data(enhanced_prompt)
                    else:
                        ai_response = self._generate_data_response(data_results, user_query)
            else:
                # Fallback to general response
                if self.api_key:
                    ai_response = self._get_ai_response(user_query, parsed_query)
                else:
                    ai_response = self._get_fallback_response(user_query, parsed_query)
            
            return {
                'text': ai_response,
                'parsed_query': parsed_query,
                'data_results': data_results,
                'visualization_data': self._prepare_visualization_data(data_results),
                'plot_type': self._suggest_plot_type(parsed_query),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'text': f"I encountered an error processing your query: {str(e)}",
                'error': True,
                'timestamp': datetime.now().isoformat()
            }
    
    def _get_ai_response(self, user_query: str, parsed_query: Dict) -> str:
        """Get AI-generated response using Mistral 7B"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": f"""
                User Query: {user_query}
                
                Parsed Information:
                - Parameters: {parsed_query.get('parameters', [])}
                - Location: {parsed_query.get('location')}
                - Time Range: {parsed_query.get('time_range')}
                - Depth Range: {parsed_query.get('depth_range')}
                
                Please provide a helpful response about this ARGO data query.
                """}
            ]
            
            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": 500,
                "temperature": 0.7
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                return f"AI response error: {response.status_code} - {response.text}"
            
        except Exception as e:
            return f"AI response unavailable: {str(e)}"
    
    def _get_fallback_response(self, user_query: str, parsed_query: Dict) -> str:
        """Provide fallback response when AI is unavailable"""
        parameters = parsed_query.get('parameters', [])
        location = parsed_query.get('location')
        time_range = parsed_query.get('time_range')
        
        response = "I understand you're looking for ARGO ocean data"
        
        if parameters:
            response += f" related to {', '.join(parameters)}"
        
        if location:
            response += f" in the {location} region"
        
        if time_range:
            response += f" for the time period {time_range}"
        
        response += ". I can help you explore this data through our visualization tools."
        
        if not self.api_key:
            response += "\n\n💡 Tip: Add your OpenAI API key in the sidebar for enhanced AI responses!"
        
        return response
    
    def _execute_data_query(self, parsed_query: Dict) -> Optional[Dict]:
        """Execute precise query on real ARGO data based on exact user question"""
        try:
            original_query = parsed_query.get('original_query', '').lower()
            
            # Extract specific float ID if mentioned
            float_ids = self._extract_float_ids(original_query)
            
            # Extract specific date if mentioned
            date_mentioned = self._extract_date(original_query)
            
            # Extract coordinates if mentioned
            coords = parsed_query.get('coordinates')
            
            # Handle specific float queries
            if float_ids:
                float_id = float_ids[0]
                df = self.argo_processor.query_by_float_id(float_id)
                
                if df.empty:
                    return {'error': f'No data found for float {float_id}'}
                
                # Get specific measurement if date is mentioned
                if date_mentioned:
                    df_date = df[df['DATE'].dt.strftime('%Y-%m-%d') == date_mentioned]
                    if not df_date.empty:
                        df = df_date
                
                # Return specific data based on what was asked
                result = {
                    'float_id': float_id,
                    'total_measurements': len(df),
                    'date_range': f"{df['DATE'].min().strftime('%Y-%m-%d')} to {df['DATE'].max().strftime('%Y-%m-%d')}",
                    'location': f"Lat: {df['latitude'].iloc[0]:.3f}°, Lon: {df['longitude'].iloc[0]:.3f}°",
                    'depth_range': f"{df['depth'].min():.1f}m to {df['depth'].max():.1f}m",
                    'temperature_range': f"{df['temperature'].min():.2f}°C to {df['temperature'].max():.2f}°C"
                }
                
                if 'salinity' in df.columns and not df['salinity'].isna().all():
                    result['salinity_range'] = f"{df['salinity'].min():.2f} to {df['salinity'].max():.2f} PSU"
                
                # If specific measurement requested
                if 'temperature' in original_query and date_mentioned:
                    specific_temp = df['temperature'].iloc[0] if not df.empty else None
                    result['specific_temperature'] = f"{specific_temp:.3f}°C" if specific_temp else "No data"
                
                return result
            
            # Handle coordinate-based queries
            elif coords:
                lat, lon = coords
                nearest_floats = self.argo_processor.find_nearest_floats(lat, lon, 5)
                return {
                    'query_location': f"Lat: {lat}°, Lon: {lon}°",
                    'nearest_floats': nearest_floats[:3],  # Top 3 nearest
                    'total_found': len(nearest_floats)
                }
            
            # Handle regional queries
            elif any(region in original_query for region in ['arabian sea', 'indian ocean', 'equator', 'bay of bengal']):
                region = self._extract_region(original_query)
                if region:
                    regional_data = self.argo_processor.get_regional_summary(region)
                    return regional_data
            
            # Handle general statistics queries
            elif any(word in original_query for word in ['how many', 'total', 'count', 'statistics']):
                metadata = self.argo_processor.get_metadata_summary()
                return {
                    'dataset_statistics': metadata,
                    'query_type': 'statistics'
                }
            
            # Default: return sample data with context
            else:
                df = self.argo_processor.load_all_profiles()
                if not df.empty:
                    sample = df.sample(n=min(3, len(df)))
                    return {
                        'sample_data': sample.to_dict('records'),
                        'total_available': len(df),
                        'unique_floats': df['float_id'].nunique(),
                        'query_type': 'general_sample'
                    }
            
            return None
            
        except Exception as e:
            print(f"ARGO data query error: {e}")
            return {'error': str(e)}
    
    def _extract_date(self, query: str) -> Optional[str]:
        """Extract date from query text"""
        import re
        
        # Look for date patterns
        date_patterns = [
            r'(\d{4}-\d{2}-\d{2})',  # YYYY-MM-DD
            r'(\d{2}-\d{2}-\d{4})',  # MM-DD-YYYY
            r'september\s+(\d{1,2}),?\s+(\d{4})',  # September 11, 2024
            r'(\d{1,2})\s+september\s+(\d{4})',   # 11 September 2024
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                if 'september' in pattern:
                    if len(match.groups()) == 2:
                        day, year = match.groups()
                        return f"{year}-09-{day.zfill(2)}"
                else:
                    return match.group(1)
        
        return None
    
    def _extract_region(self, query: str) -> Optional[str]:
        """Extract region name from query"""
        regions = {
            'arabian sea': 'arabian_sea',
            'bay of bengal': 'bay_of_bengal', 
            'indian ocean': 'indian_ocean',
            'equator': 'equatorial',
            'equatorial': 'equatorial'
        }
        
        for region_name, region_key in regions.items():
            if region_name in query:
                return region_key
        
        return None
    
    def _get_ai_response_with_data(self, enhanced_prompt: str) -> str:
        """Get AI response with real data context"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": enhanced_prompt}
            ]
            
            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": 600,
                "temperature": 0.3  # Lower temperature for more factual responses
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                return f"AI response error: {response.status_code}"
                
        except Exception as e:
            return f"AI response unavailable: {str(e)}"
    
    def _generate_data_response(self, data_results: Dict, user_query: str) -> str:
        """Generate response based on data when AI is unavailable"""
        if data_results.get('error'):
            return f"I found an issue with your query: {data_results['error']}"
        
        query_lower = user_query.lower()
        
        # Handle float-specific queries
        if 'float_id' in data_results:
            float_id = data_results['float_id']
            response = f"Based on the ARGO dataset, here's what I found for float {float_id}:\n\n"
            
            if 'specific_temperature' in data_results:
                response += f"🌡️ Temperature: {data_results['specific_temperature']}\n"
            
            response += f"📍 Location: {data_results['location']}\n"
            response += f"📊 Total measurements: {data_results['total_measurements']}\n"
            response += f"📅 Data period: {data_results['date_range']}\n"
            response += f"🌊 Depth range: {data_results['depth_range']}\n"
            response += f"🌡️ Temperature range: {data_results['temperature_range']}\n"
            
            if 'salinity_range' in data_results:
                response += f"🧂 Salinity range: {data_results['salinity_range']}\n"
            
            return response
        
        # Handle coordinate queries
        elif 'nearest_floats' in data_results:
            response = f"Near coordinates {data_results['query_location']}, I found {data_results['total_found']} ARGO floats.\n\n"
            response += "🎯 Nearest floats:\n"
            
            for i, float_info in enumerate(data_results['nearest_floats'], 1):
                response += f"{i}. Float {float_info['float_id']} - "
                response += f"Lat: {float_info['latitude']:.3f}°, Lon: {float_info['longitude']:.3f}° "
                response += f"(Distance: {float_info['distance_degrees']:.2f}°)\n"
            
            return response
        
        # Handle regional queries
        elif 'region' in data_results:
            region = data_results['region']
            response = f"📊 ARGO data summary for {region}:\n\n"
            response += f"🔢 Total measurements: {data_results['total_measurements']}\n"
            response += f"🎯 Unique floats: {data_results['unique_floats']}\n"
            
            if data_results['temperature_stats']['mean']:
                temp_stats = data_results['temperature_stats']
                response += f"🌡️ Temperature: {temp_stats['min']:.1f}°C to {temp_stats['max']:.1f}°C (avg: {temp_stats['mean']:.1f}°C)\n"
            
            if data_results.get('salinity_stats') and data_results['salinity_stats']['mean']:
                sal_stats = data_results['salinity_stats']
                response += f"🧂 Salinity: {sal_stats['min']:.1f} to {sal_stats['max']:.1f} PSU (avg: {sal_stats['mean']:.1f} PSU)\n"
            
            return response
        
        # Handle statistics queries
        elif 'dataset_statistics' in data_results:
            stats = data_results['dataset_statistics']
            response = "📈 ARGO Dataset Statistics:\n\n"
            response += f"🔢 Total profiles: {stats.get('total_profiles', 'N/A')}\n"
            response += f"🎯 Unique floats: {stats.get('unique_floats', 'N/A')}\n"
            
            if stats.get('date_range'):
                response += f"📅 Data period: {stats['date_range']['start']} to {stats['date_range']['end']}\n"
            
            if stats.get('geographic_bounds'):
                bounds = stats['geographic_bounds']
                response += f"🌍 Geographic coverage: {bounds['lat_min']:.1f}° to {bounds['lat_max']:.1f}° latitude, "
                response += f"{bounds['lon_min']:.1f}° to {bounds['lon_max']:.1f}° longitude\n"
            
            return response
        
        # Default response
        return "I've processed your query against the ARGO dataset. The data shows oceanographic measurements from autonomous floats worldwide, including temperature, salinity, and pressure profiles at various depths."
    
    def _extract_float_ids(self, query: str) -> List[str]:
        """Extract float IDs from query text"""
        # Look for patterns like "float 1901730" or "2901801"
        float_patterns = [
            r'float\s+(\d{7})',
            r'\b(\d{7})\b'
        ]
        
        float_ids = []
        for pattern in float_patterns:
            matches = re.findall(pattern, query, re.IGNORECASE)
            float_ids.extend(matches)
        
        return list(set(float_ids))  # Remove duplicates
    
    def _prepare_visualization_data(self, data_results: Optional[Dict]) -> Optional[Dict]:
        """Prepare data for visualization"""
        if not data_results or not isinstance(data_results, dict):
            return None
        
        # Handle different data result formats
        if 'nearest_floats' in data_results:
            floats = data_results['nearest_floats']
            return {
                'x': [float_info.get('longitude') for float_info in floats],
                'y': [float_info.get('latitude') for float_info in floats],
                'z': [1] * len(floats),  # Default value for visualization
                'labels': [f"Float {float_info.get('float_id')}" for float_info in floats]
            }
        elif 'sample_data' in data_results:
            sample = data_results['sample_data']
            return {
                'x': [item.get('longitude') for item in sample],
                'y': [item.get('latitude') for item in sample],
                'z': [item.get('temperature') for item in sample],
                'labels': [f"Float {item.get('float_id')}" for item in sample]
            }
        
        return None
    
    def _suggest_plot_type(self, parsed_query: Dict) -> str:
        """Suggest appropriate plot type based on query"""
        parameters = parsed_query.get('parameters', [])
        
        if 'profile' in str(parsed_query).lower():
            return 'line'
        elif any(param in ['temperature', 'salinity'] for param in parameters):
            return 'heatmap'
        elif parsed_query.get('location'):
            return 'scatter_mapbox'
        else:
            return 'scatter'