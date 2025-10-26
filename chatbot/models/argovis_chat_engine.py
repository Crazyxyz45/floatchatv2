import requests
import json
import re
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import logging

class ArgovisChatEngine:
    """
    Complete chat engine using only Argovis API - no CSV data
    """
    
    def __init__(self, api_key: str = "7b22aad973cc41a0bcf64bbbf80a09cf975d8bed"):
        self.argovis_api_key = api_key
        self.argovis_base_url = "https://argovis-api.colorado.edu"
        self.mistral_api_key = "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"
        self.mistral_base_url = "https://openrouter.ai/api/v1"
        self.model = "mistralai/mistral-7b-instruct"
        
        self.headers = {
            "x-argokey": self.argovis_api_key,
            "Content-Type": "application/json"
        }
        
        # Initialize session for Argovis API
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def process_query(self, user_query: str, conversation_context: str = "") -> Dict[str, Any]:
        """
        Process user query using ONLY Argovis API data
        """
        try:
            self.logger.info(f"Processing query: {user_query}")
            
            # Get real-time data from Argovis API
            argovis_data = self._query_argovis_api(user_query)
            
            if argovis_data and argovis_data.get('success'):
                # Format the response with real Argovis data
                formatted_response = self._format_argovis_response(argovis_data, user_query)
                
                # Enhance with AI if available
                if self.mistral_api_key:
                    enhanced_response = self._enhance_with_ai(formatted_response, user_query, conversation_context)
                    return {
                        'text': enhanced_response,
                        'data_source': 'argovis_api',
                        'raw_data': argovis_data,
                        'timestamp': datetime.now().isoformat()
                    }
                else:
                    return {
                        'text': formatted_response,
                        'data_source': 'argovis_api',
                        'raw_data': argovis_data,
                        'timestamp': datetime.now().isoformat()
                    }
            else:
                # No specific data found, but still use Argovis for general info
                general_response = self._get_general_argovis_info(user_query)
                return {
                    'text': general_response,
                    'data_source': 'argovis_api_general',
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Error processing query: {str(e)}")
            return {
                'text': f"I'm having trouble accessing the live Argovis database right now. Error: {str(e)}. Please try again or ask about general oceanographic topics.",
                'error': True,
                'timestamp': datetime.now().isoformat()
            }
    
    def _query_argovis_api(self, query: str) -> Dict[str, Any]:
        """
        Query Argovis API based on user input
        """
        try:
            query_lower = query.lower()
            
            # Extract coordinates if mentioned
            coords = self._extract_coordinates(query)
            
            # Extract regions
            region_bounds = self._get_region_bounds(query_lower)
            
            # Extract time periods
            time_range = self._extract_time_range(query)
            
            # Extract platform/float IDs
            platform_ids = self._extract_platform_ids(query)
            
            # Build API query parameters
            params = {
                'limit': 100
            }
            
            # Add time constraints
            if time_range:
                params.update(time_range)
            else:
                # Default to recent data (last 30 days)
                end_date = datetime.now()
                start_date = end_date - timedelta(days=30)
                params['startDate'] = start_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
                params['endDate'] = end_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
            
            # Add geographic constraints
            if coords:
                lat, lon = coords
                # Create a small box around the coordinates
                polygon = [
                    [lon - 2, lat - 2],
                    [lon + 2, lat - 2],
                    [lon + 2, lat + 2],
                    [lon - 2, lat + 2],
                    [lon - 2, lat - 2]
                ]
                params['polygon'] = json.dumps(polygon)
            elif region_bounds:
                polygon = [
                    [region_bounds['lon_min'], region_bounds['lat_min']],
                    [region_bounds['lon_max'], region_bounds['lat_min']],
                    [region_bounds['lon_max'], region_bounds['lat_max']],
                    [region_bounds['lon_min'], region_bounds['lat_max']],
                    [region_bounds['lon_min'], region_bounds['lat_min']]
                ]
                params['polygon'] = json.dumps(polygon)
            
            # Add platform filter
            if platform_ids:
                params['platform'] = platform_ids
            
            # Make API request
            url = f"{self.argovis_base_url}/argo"
            self.logger.info(f"Querying Argovis API: {url} with params: {params}")
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            if data:
                # Process the data based on query type
                processed_data = self._process_argovis_data(data, query_lower)
                return {
                    'success': True,
                    'data': processed_data,
                    'raw_count': len(data),
                    'query_params': params
                }
            else:
                return {
                    'success': False,
                    'error': 'No data found for your query',
                    'query_params': params
                }
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Argovis API request failed: {str(e)}")
            return {
                'success': False,
                'error': f'API request failed: {str(e)}'
            }
        except Exception as e:
            self.logger.error(f"Error querying Argovis API: {str(e)}")
            return {
                'success': False,
                'error': f'Query processing error: {str(e)}'
            }
    
    def _process_argovis_data(self, raw_data: List[Dict], query: str) -> Dict[str, Any]:
        """
        Process raw Argovis data based on query type
        """
        if not raw_data:
            return {'error': 'No data available'}
        
        # Extract measurements from all profiles
        all_temps = []
        all_salinities = []
        all_pressures = []
        platforms = set()
        locations = []
        dates = []
        
        for profile in raw_data:
            platform_id = profile.get('platform')
            if platform_id:
                platforms.add(platform_id)
            
            lat = profile.get('lat')
            lon = profile.get('lon')
            if lat is not None and lon is not None:
                locations.append({'lat': lat, 'lon': lon})
            
            date = profile.get('date')
            if date:
                dates.append(date)
            
            measurements = profile.get('measurements', [])
            for measurement in measurements:
                if 'temp' in measurement and measurement['temp'] is not None:
                    all_temps.append(measurement['temp'])
                if 'psal' in measurement and measurement['psal'] is not None:
                    all_salinities.append(measurement['psal'])
                if 'pres' in measurement and measurement['pres'] is not None:
                    all_pressures.append(measurement['pres'])
        
        # Calculate statistics
        result = {
            'total_profiles': len(raw_data),
            'unique_platforms': len(platforms),
            'platforms': list(platforms)[:10],  # Limit to first 10
            'date_range': {
                'earliest': min(dates) if dates else None,
                'latest': max(dates) if dates else None
            }
        }
        
        if all_temps:
            result['temperature_stats'] = {
                'count': len(all_temps),
                'min': round(min(all_temps), 2),
                'max': round(max(all_temps), 2),
                'avg': round(sum(all_temps) / len(all_temps), 2)
            }
        
        if all_salinities:
            result['salinity_stats'] = {
                'count': len(all_salinities),
                'min': round(min(all_salinities), 2),
                'max': round(max(all_salinities), 2),
                'avg': round(sum(all_salinities) / len(all_salinities), 2)
            }
        
        if all_pressures:
            result['depth_stats'] = {
                'count': len(all_pressures),
                'min': round(min(all_pressures), 1),
                'max': round(max(all_pressures), 1),
                'avg': round(sum(all_pressures) / len(all_pressures), 1)
            }
        
        if locations:
            result['geographic_coverage'] = {
                'locations_count': len(locations),
                'lat_range': {
                    'min': round(min(loc['lat'] for loc in locations), 3),
                    'max': round(max(loc['lat'] for loc in locations), 3)
                },
                'lon_range': {
                    'min': round(min(loc['lon'] for loc in locations), 3),
                    'max': round(max(loc['lon'] for loc in locations), 3)
                }
            }
        
        return result
    
    def _format_argovis_response(self, argovis_data: Dict, query: str) -> str:
        """
        Format Argovis API response into readable text
        """
        if not argovis_data.get('success'):
            return f"❌ No data found: {argovis_data.get('error', 'Unknown error')}"
        
        data = argovis_data['data']
        query_lower = query.lower()
        
        response = "🌊 **Live Argovis Data Results:**\n\n"
        
        # Add data summary
        response += f"📊 **Data Summary:**\n"
        response += f"- Profiles found: {data.get('total_profiles', 0)}\n"
        response += f"- Unique ARGO platforms: {data.get('unique_platforms', 0)}\n"
        
        if data.get('platforms'):
            response += f"- Active platforms: {', '.join(data['platforms'][:5])}\n"
        
        if data.get('date_range'):
            date_range = data['date_range']
            if date_range.get('earliest') and date_range.get('latest'):
                response += f"- Data period: {date_range['earliest'][:10]} to {date_range['latest'][:10]}\n"
        
        response += "\n"
        
        # Add specific measurements based on query
        if 'temperature' in query_lower and data.get('temperature_stats'):
            temp_stats = data['temperature_stats']
            response += f"🌡️ **Temperature Analysis:**\n"
            response += f"- Average: {temp_stats['avg']}°C\n"
            response += f"- Range: {temp_stats['min']}°C to {temp_stats['max']}°C\n"
            response += f"- Measurements: {temp_stats['count']}\n\n"
        
        if 'salinity' in query_lower and data.get('salinity_stats'):
            sal_stats = data['salinity_stats']
            response += f"🧂 **Salinity Analysis:**\n"
            response += f"- Average: {sal_stats['avg']} PSU\n"
            response += f"- Range: {sal_stats['min']} to {sal_stats['max']} PSU\n"
            response += f"- Measurements: {sal_stats['count']}\n\n"
        
        if data.get('depth_stats'):
            depth_stats = data['depth_stats']
            response += f"🌊 **Depth Coverage:**\n"
            response += f"- Average depth: {depth_stats['avg']}m\n"
            response += f"- Depth range: {depth_stats['min']}m to {depth_stats['max']}m\n"
            response += f"- Pressure measurements: {depth_stats['count']}\n\n"
        
        if data.get('geographic_coverage'):
            geo = data['geographic_coverage']
            response += f"🌍 **Geographic Coverage:**\n"
            response += f"- Latitude: {geo['lat_range']['min']}° to {geo['lat_range']['max']}°\n"
            response += f"- Longitude: {geo['lon_range']['min']}° to {geo['lon_range']['max']}°\n"
            response += f"- Locations: {geo['locations_count']}\n\n"
        
        response += "✅ **Data Source:** Live Argovis API with real-time ARGO float network"
        
        return response
    
    def _get_general_argovis_info(self, query: str) -> str:
        """
        Get general information when no specific data is found
        """
        try:
            # Try to get recent data as a fallback
            params = {
                'limit': 10,
                'startDate': (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
                'endDate': datetime.now().strftime('%Y-%m-%dT%H:%M:%S.%fZ')
            }
            
            response = self.session.get(f"{self.argovis_base_url}/argo", params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if data:
                    platforms = list(set([p.get('platform') for p in data if p.get('platform')]))
                    
                    return f"""🌊 **Connected to Live Argovis Database!**

**Recent Activity (Last 7 days):**
- New profiles: {len(data)}
- Active platforms: {len(platforms)}
- Sample platforms: {', '.join(platforms[:5])}

**Available Data Types:**
- Real-time temperature profiles
- Salinity measurements
- Pressure/depth data
- Geographic positions

**Try asking:**
- "Temperature in Indian Ocean"
- "Salinity near 15°N, 68°E"
- "Recent data from ARGO floats"
- "Ocean conditions in Arabian Sea"

I'm connected to the live ARGO float network with thousands of active sensors worldwide!"""
            
        except Exception as e:
            pass
        
        return """🌊 **FloatChat - Live Ocean Data Assistant**

I'm connected to the Argovis API for real-time ARGO float data! 

**What I can help you with:**
- Live ocean temperature and salinity data
- Specific ARGO float information
- Regional ocean analysis
- Recent measurements from the global network

**Try asking about:**
- Specific ocean regions (Indian Ocean, Arabian Sea, etc.)
- Coordinates (e.g., "data near 15°N, 68°E")
- ARGO float platforms
- Recent oceanographic measurements

Ask me anything about live ocean data!"""
    
    def _enhance_with_ai(self, argovis_response: str, query: str, context: str) -> str:
        """
        Enhance Argovis data with AI insights
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.mistral_api_key}",
                "Content-Type": "application/json"
            }
            
            system_prompt = """You are FloatChat, an expert oceanographer AI assistant. You have access to real-time ARGO float data through the Argovis API. 

Your role is to:
1. Interpret and explain the live oceanographic data provided
2. Add scientific context and insights
3. Maintain conversation continuity
4. Provide educational value about ocean science

Always emphasize that the data is live and real-time from the ARGO float network."""
            
            user_prompt = f"""
Live Argovis Data Response:
{argovis_response}

User Query: {query}

Previous Conversation Context:
{context}

Please enhance this real-time ocean data with scientific insights, explanations, and context. Keep the response conversational and educational while highlighting that this is live data from the ARGO network.
"""
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
            
            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": 800,
                "temperature": 0.7
            }
            
            response = requests.post(
                f"{self.mistral_base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result["choices"][0]["message"]["content"]
                return ai_response
            else:
                # Return original Argovis response if AI fails
                return argovis_response
                
        except Exception as e:
            self.logger.error(f"AI enhancement failed: {str(e)}")
            # Return original Argovis response if AI fails
            return argovis_response
    
    def _extract_coordinates(self, query: str) -> Optional[tuple]:
        """Extract coordinates from query"""
        coord_patterns = [
            r'(-?\d+\.?\d*)[°\s]*[ns]?\s*,?\s*(-?\d+\.?\d*)[°\s]*[ew]?',
            r'lat(?:itude)?\s*[:\s]\s*(-?\d+\.?\d*)\s*,?\s*lon(?:gitude)?\s*[:\s]\s*(-?\d+\.?\d*)',
            r'(-?\d+\.?\d*)\s*degrees?\s*[ns]\s*,?\s*(-?\d+\.?\d*)\s*degrees?\s*[ew]'
        ]
        
        for pattern in coord_patterns:
            match = re.search(pattern, query.lower())
            if match:
                try:
                    lat, lon = float(match.group(1)), float(match.group(2))
                    if -90 <= lat <= 90 and -180 <= lon <= 180:
                        return (lat, lon)
                except ValueError:
                    continue
        
        return None
    
    def _get_region_bounds(self, query: str) -> Optional[Dict]:
        """Get geographic bounds for named regions"""
        regions = {
            'indian ocean': {'lat_min': -40, 'lat_max': 30, 'lon_min': 20, 'lon_max': 120},
            'pacific ocean': {'lat_min': -60, 'lat_max': 60, 'lon_min': 120, 'lon_max': -70},
            'atlantic ocean': {'lat_min': -60, 'lat_max': 70, 'lon_min': -80, 'lon_max': 20},
            'arabian sea': {'lat_min': 0, 'lat_max': 30, 'lon_min': 50, 'lon_max': 80},
            'bay of bengal': {'lat_min': 5, 'lat_max': 25, 'lon_min': 80, 'lon_max': 100},
            'mediterranean': {'lat_min': 30, 'lat_max': 46, 'lon_min': -6, 'lon_max': 36},
            'equator': {'lat_min': -5, 'lat_max': 5, 'lon_min': -180, 'lon_max': 180},
            'equatorial': {'lat_min': -5, 'lat_max': 5, 'lon_min': -180, 'lon_max': 180}
        }
        
        for region_name, bounds in regions.items():
            if region_name in query:
                return bounds
        
        return None
    
    def _extract_time_range(self, query: str) -> Optional[Dict]:
        """Extract time range from query"""
        query_lower = query.lower()
        
        if 'recent' in query_lower or 'latest' in query_lower:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)
            return {
                'startDate': start_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
                'endDate': end_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
            }
        elif 'last week' in query_lower:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)
            return {
                'startDate': start_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
                'endDate': end_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
            }
        elif 'last month' in query_lower:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)
            return {
                'startDate': start_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
                'endDate': end_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
            }
        
        return None
    
    def _extract_platform_ids(self, query: str) -> Optional[List[str]]:
        """Extract platform/float IDs from query"""
        platform_patterns = [
            r'float\s+(\d{7})',
            r'platform\s+(\d{7})',
            r'\b(\d{7})\b'
        ]
        
        platform_ids = []
        for pattern in platform_patterns:
            matches = re.findall(pattern, query, re.IGNORECASE)
            platform_ids.extend(matches)
        
        return list(set(platform_ids)) if platform_ids else None