import requests
import json
import re
import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import logging
from dotenv import load_dotenv
import pandas as pd

from argo_fetcher import fetch_profiles

class FinalChatEngine:
    """
    Final chat engine with clear separation:
    - Mistral AI for LLM responses
    - Argovis API for ocean data
    """
    
    def __init__(self):
        # Load .env if present
        load_dotenv()

        # Mistral AI Configuration (prefer env)
        self.mistral_api_key = os.getenv(
            "MISTRAL_API_KEY",
            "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",
        )
        self.mistral_base_url = os.getenv("MISTRAL_BASE_URL", "https://openrouter.ai/api/v1")
        self.mistral_model = os.getenv("MISTRAL_MODEL", "mistralai/mistral-7b-instruct")
        
        # Argovis API Configuration (prefer env)
        self.argovis_api_key = os.getenv(
            "ARGO_API_KEY",
            "7b22aad973cc41a0bcf64bbbf80a09cf975d8bed",
        )
        self.argovis_base_url = "https://argovis-api.colorado.edu"
        
        # Setup Argovis session
        self.argovis_headers = {
            "x-argokey": self.argovis_api_key,
            "Content-Type": "application/json"
        }
        self.argovis_session = requests.Session()
        self.argovis_session.headers.update(self.argovis_headers)
        
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def process_query(self, user_query: str, conversation_context: str = "") -> Dict[str, Any]:
        """
        Main query processing with dual API approach
        """
        try:
            self.logger.info(f"Processing query: {user_query}")
            
            # Step 1: Get live ocean data from Argovis (chunked fetch when date range recognized)
            ocean_data = self._get_argovis_data(user_query)
            
            # Step 2: Create enhanced prompt with ocean data
            enhanced_prompt = self._create_enhanced_prompt(user_query, ocean_data, conversation_context)
            
            # Step 3: Get AI response from Mistral
            ai_response = self._get_mistral_response(enhanced_prompt)
            
            return {
                'text': ai_response,
                'ocean_data': ocean_data,
                'data_source': 'argovis_api + mistral_ai',
                'timestamp': datetime.now().isoformat(),
                'success': True
            }
            
        except Exception as e:
            self.logger.error(f"Error in process_query: {str(e)}")
            return {
                'text': f"I'm having trouble processing your request. Error: {str(e)}",
                'error': True,
                'timestamp': datetime.now().isoformat()
            }
    
    def _get_argovis_data(self, query: str) -> Dict[str, Any]:
        """Get ocean data using Argovis API. If the query contains an explicit date range,
        use chunked profile fetch for robustness; otherwise fall back to lightweight recent fetch."""
        try:
            query_lower = query.lower()
            
            # Try to extract explicit date range like 2022-09-01 to 2022-09-30
            date_matches = re.findall(r"(\d{4}-\d{2}-\d{2})", query_lower)
            if len(date_matches) >= 2:
                start_date, end_date = date_matches[0], date_matches[1]
                bbox = [20, -40, 120, 30]  # default Indian Ocean
                # If bbox provided in query as lonW,latS,lonE,latN capture it
                bbox_match = re.search(r"bbox\s*[:=]\s*\[?\s*(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)\s*\]?", query_lower)
                if bbox_match:
                    bbox = [float(bbox_match.group(i)) for i in range(1, 5)]

                df = fetch_profiles(self.argovis_api_key, start_date, end_date, bbox=bbox, chunk_days=14)
                processed = self._summarize_dataframe(df)
                return {
                    'success': True,
                    'data': processed,
                    'raw_count': int(len(df))
                }
            
            # Month-only detection like "sep 2022" or "september 2022"
            month_match = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec|january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{4})\b", query_lower)
            if month_match:
                month_str = month_match.group(1)
                year = int(month_match.group(2))
                month_map = {
                    'jan':1,'january':1,'feb':2,'february':2,'mar':3,'march':3,'apr':4,'april':4,'may':5,
                    'jun':6,'june':6,'jul':7,'july':7,'aug':8,'august':8,'sep':9,'sept':9,'september':9,
                    'oct':10,'october':10,'nov':11,'november':11,'dec':12,'december':12
                }
                month = month_map[month_str]
                start_date = datetime(year, month, 1)
                # compute end of month
                if month == 12:
                    end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
                else:
                    end_date = datetime(year, month + 1, 1) - timedelta(days=1)
                bbox = [20, -40, 120, 30]
                df = fetch_profiles(self.argovis_api_key, start_date, end_date, bbox=bbox, chunk_days=14)
                processed = self._summarize_dataframe(df)
                return {
                    'success': True,
                    'data': processed,
                    'raw_count': int(len(df))
                }

            # Otherwise, use lightweight recent search endpoint
            params = self._build_argovis_params(query_lower)
            url = f"{self.argovis_base_url}/argo"
            self.logger.info(f"Argovis API request: {url} with params: {params}")
            response = self.argovis_session.get(url, params=params, timeout=30)
            response.raise_for_status()
            raw_data = response.json()
            if raw_data:
                processed_data = self._process_argovis_response(raw_data, query_lower)
                return {
                    'success': True,
                    'data': processed_data,
                    'raw_count': len(raw_data)
                }
            else:
                return {'success': False, 'message': 'No ocean data found for your query'}
                
        except Exception as e:
            self.logger.error(f"Argovis API error: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    def _summarize_dataframe(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Convert the DataFrame from fetch_profiles into the summary structure expected by UI."""
        if df is None or df.empty:
            return {'message': 'No data available'}

        temperatures = df['temp'].dropna().tolist() if 'temp' in df.columns else []
        salinities = df['psal'].dropna().tolist() if 'psal' in df.columns else []
        pressures = df['pres'].dropna().tolist() if 'pres' in df.columns else []

        platforms = set(df['platform_number'].dropna().astype(str).tolist()) if 'platform_number' in df.columns else set()
        locations = df[['lat', 'lon']].dropna().to_dict('records') if set(['lat','lon']).issubset(df.columns) else []
        dates = df['timestamp'].dropna().astype(str).tolist() if 'timestamp' in df.columns else []

        latest_profile = None
        if 'timestamp' in df.columns and 'pres' in df.columns:
            # latest by timestamp
            df_sorted = df.dropna(subset=['timestamp']).sort_values('timestamp')
            if not df_sorted.empty:
                latest_time = df_sorted['timestamp'].iloc[-1]
                latest = df_sorted[df_sorted['timestamp'] == latest_time]
                latest_profile = {
                    'date': str(latest_time),
                    'platform': str(latest['platform_number'].dropna().iloc[-1]) if 'platform_number' in latest.columns and not latest['platform_number'].dropna().empty else None,
                    'paired': {
                        'depth': latest['pres'].dropna().tolist(),
                        'temperature': latest['temp'].dropna().tolist() if 'temp' in latest.columns else [],
                        'salinity': latest['psal'].dropna().tolist() if 'psal' in latest.columns else [],
                    }
                }

        summary = {
            'total_profiles': int(df['profile_id'].nunique()) if 'profile_id' in df.columns else 0,
            'unique_platforms': len(platforms),
            'platforms': list(platforms)[:10],
            'measurement_counts': {
                'temperature': len(temperatures),
                'salinity': len(salinities),
                'pressure': len(pressures)
            },
            'samples': {
                'temperature': temperatures[:200],
                'salinity': salinities[:200],
                'pressure': pressures[:200]
            }
        }

        if temperatures:
            summary['temperature_stats'] = {
                'min': round(min(temperatures), 2),
                'max': round(max(temperatures), 2),
                'avg': round(sum(temperatures) / len(temperatures), 2)
            }
        if salinities:
            summary['salinity_stats'] = {
                'min': round(min(salinities), 2),
                'max': round(max(salinities), 2),
                'avg': round(sum(salinities) / len(salinities), 2)
            }
        if pressures:
            summary['depth_stats'] = {
                'min': round(min(pressures), 1),
                'max': round(max(pressures), 1),
                'avg': round(sum(pressures) / len(pressures), 1)
            }
        if dates:
            summary['date_range'] = {
                'earliest': min(dates),
                'latest': max(dates)
            }
        if locations:
            summary['geographic_bounds'] = {
                'lat_min': round(min(loc['lat'] for loc in locations), 3),
                'lat_max': round(max(loc['lat'] for loc in locations), 3),
                'lon_min': round(min(loc['lon'] for loc in locations), 3),
                'lon_max': round(max(loc['lon'] for loc in locations), 3)
            }
        if latest_profile:
            summary['latest_profile'] = latest_profile
        # Provide full data table rows for UI (all rows)
        cols = [c for c in ['timestamp', 'lat', 'lon', 'pres', 'temp', 'psal', 'platform_number', 'profile_id'] if c in df.columns]
        if cols:
            try:
                summary['table_rows'] = df[cols].to_dict('records')
                summary['table_row_count'] = int(len(df))
            except Exception:
                pass

        return summary
    
    def _build_argovis_params(self, query: str) -> Dict[str, Any]:
        """
        Build Argovis API parameters from query
        """
        params = {'limit': 50}
        
        # Add time range (default to last 30 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        if 'recent' in query or 'latest' in query:
            start_date = end_date - timedelta(days=7)
        elif 'last week' in query:
            start_date = end_date - timedelta(days=7)
        elif 'last month' in query:
            start_date = end_date - timedelta(days=30)
        
        params['startDate'] = start_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
        params['endDate'] = end_date.strftime('%Y-%m-%dT%H:%M:%S.%fZ')
        
        # Add geographic constraints
        coords = self._extract_coordinates(query)
        if coords:
            lat, lon = coords
            polygon = [
                [lon - 2, lat - 2], [lon + 2, lat - 2],
                [lon + 2, lat + 2], [lon - 2, lat + 2],
                [lon - 2, lat - 2]
            ]
            params['polygon'] = json.dumps(polygon)
        else:
            # Check for regions
            region_bounds = self._get_region_bounds(query)
            if region_bounds:
                polygon = [
                    [region_bounds['lon_min'], region_bounds['lat_min']],
                    [region_bounds['lon_max'], region_bounds['lat_min']],
                    [region_bounds['lon_max'], region_bounds['lat_max']],
                    [region_bounds['lon_min'], region_bounds['lat_max']],
                    [region_bounds['lon_min'], region_bounds['lat_min']]
                ]
                params['polygon'] = json.dumps(polygon)
        
        # Add platform filter
        platform_ids = self._extract_platform_ids(query)
        if platform_ids:
            params['platform'] = platform_ids
        
        return params
    
    def _process_argovis_response(self, raw_data: List[Dict], query: str) -> Dict[str, Any]:
        """
        Process raw Argovis data into structured format
        """
        if not raw_data:
            return {'message': 'No data available'}
        
        # Extract all measurements
        temperatures = []
        salinities = []
        pressures = []
        platforms = set()
        locations = []
        dates = []
        latest_profile_with_measurements = None
        latest_profile_date = None
        
        for profile in raw_data:
            # Platform info
            if profile.get('platform'):
                platforms.add(profile['platform'])
            
            # Location info
            if profile.get('lat') is not None and profile.get('lon') is not None:
                locations.append({
                    'lat': profile['lat'],
                    'lon': profile['lon']
                })
            
            # Date info
            if profile.get('date'):
                dates.append(profile['date'])
            
            # Measurements
            for measurement in profile.get('measurements', []):
                if measurement.get('temp') is not None:
                    temperatures.append(measurement['temp'])
                if measurement.get('psal') is not None:
                    salinities.append(measurement['psal'])
                if measurement.get('pres') is not None:
                    pressures.append(measurement['pres'])

            # Track the most recent profile that has measurements for plotting
            if profile.get('measurements'):
                try:
                    profile_dt = datetime.fromisoformat(profile.get('date').replace('Z', '+00:00')) if profile.get('date') else None
                except Exception:
                    profile_dt = None
                if profile_dt and (latest_profile_date is None or profile_dt > latest_profile_date):
                    latest_profile_with_measurements = profile
                    latest_profile_date = profile_dt
        
        # Build summary
        summary = {
            'total_profiles': len(raw_data),
            'unique_platforms': len(platforms),
            'platforms': list(platforms)[:10],
            'measurement_counts': {
                'temperature': len(temperatures),
                'salinity': len(salinities),
                'pressure': len(pressures)
            }
        }
        
        # Add statistics
        if temperatures:
            summary['temperature_stats'] = {
                'min': round(min(temperatures), 2),
                'max': round(max(temperatures), 2),
                'avg': round(sum(temperatures) / len(temperatures), 2)
            }
        
        if salinities:
            summary['salinity_stats'] = {
                'min': round(min(salinities), 2),
                'max': round(max(salinities), 2),
                'avg': round(sum(salinities) / len(salinities), 2)
            }
        
        if pressures:
            summary['depth_stats'] = {
                'min': round(min(pressures), 1),
                'max': round(max(pressures), 1),
                'avg': round(sum(pressures) / len(pressures), 1)
            }
        
        if dates:
            summary['date_range'] = {
                'earliest': min(dates),
                'latest': max(dates)
            }
        
        if locations:
            summary['geographic_bounds'] = {
                'lat_min': round(min(loc['lat'] for loc in locations), 3),
                'lat_max': round(max(loc['lat'] for loc in locations), 3),
                'lon_min': round(min(loc['lon'] for loc in locations), 3),
                'lon_max': round(max(loc['lon'] for loc in locations), 3)
            }
        
        # Attach sample arrays (trimmed) for optional value display/plots
        summary['samples'] = {
            'temperature': temperatures[:200],
            'salinity': salinities[:200],
            'pressure': pressures[:200]
        }

        # Attach paired profile data (depth vs temp/sal) from the latest profile if available
        if latest_profile_with_measurements:
            paired = {'depth': [], 'temperature': [], 'salinity': []}
            for m in latest_profile_with_measurements.get('measurements', []):
                if m.get('pres') is not None:
                    paired['depth'].append(m.get('pres'))
                    paired['temperature'].append(m.get('temp'))
                    paired['salinity'].append(m.get('psal'))
            summary['latest_profile'] = {
                'date': latest_profile_with_measurements.get('date'),
                'platform': latest_profile_with_measurements.get('platform'),
                'lat': latest_profile_with_measurements.get('lat'),
                'lon': latest_profile_with_measurements.get('lon'),
                'paired': paired
            }

            # Build compact table rows from the latest profile (up to 200 rows)
            table_rows = []
            for d, t, s in zip(paired.get('depth', []), paired.get('temperature', []), paired.get('salinity', [])):
                table_rows.append({
                    'timestamp': latest_profile_with_measurements.get('date'),
                    'lat': latest_profile_with_measurements.get('lat'),
                    'lon': latest_profile_with_measurements.get('lon'),
                    'pres': d,
                    'temp': t,
                    'psal': s,
                    'platform': latest_profile_with_measurements.get('platform')
                })
            if table_rows:
                summary['table_rows'] = table_rows[:200]

        return summary
    
    def _create_enhanced_prompt(self, query: str, ocean_data: Dict, context: str) -> str:
        """
        Create enhanced prompt combining query, ocean data, and context
        """
        base_prompt = f"""You are FloatChat, an expert oceanographer AI assistant with access to live ARGO float data.

User Query: {query}

"""
        
        # Add ocean data if available
        if ocean_data.get('success') and ocean_data.get('data'):
            data = ocean_data['data']
            base_prompt += f"""Live Ocean Data from Argovis API:
- Total profiles found: {data.get('total_profiles', 0)}
- Unique ARGO platforms: {data.get('unique_platforms', 0)}
- Active platforms: {', '.join(data.get('platforms', [])[:5])}
"""
            
            if data.get('temperature_stats'):
                temp = data['temperature_stats']
                base_prompt += f"- Temperature range: {temp['min']}°C to {temp['max']}°C (avg: {temp['avg']}°C)\n"
            
            if data.get('salinity_stats'):
                sal = data['salinity_stats']
                base_prompt += f"- Salinity range: {sal['min']} to {sal['max']} PSU (avg: {sal['avg']} PSU)\n"
            
            if data.get('depth_stats'):
                depth = data['depth_stats']
                base_prompt += f"- Depth range: {depth['min']}m to {depth['max']}m (avg: {depth['avg']}m)\n"
            
            if data.get('date_range'):
                dates = data['date_range']
                base_prompt += f"- Data period: {dates['earliest'][:10]} to {dates['latest'][:10]}\n"
            
            base_prompt += "\n"
        
        # Add conversation context
        if context:
            base_prompt += f"""Previous Conversation Context:
{context}

"""
        
        base_prompt += """Please provide a comprehensive, educational response about this ocean data. 
- Use the live ARGO data provided above
- Explain the oceanographic significance
- Be conversational and engaging
- Highlight that this is real-time data from the global ARGO network
- If no specific data was found, provide general oceanographic information and suggest specific queries

Respond as FloatChat, the ocean data expert."""
        
        return base_prompt
    
    def _get_mistral_response(self, prompt: str) -> str:
        """
        Get response from Mistral AI with robust error handling
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.mistral_api_key}",
                "Content-Type": "application/json"
            }
            
            messages = [
                {
                    "role": "system", 
                    "content": "You are FloatChat, an expert oceanographer AI assistant with access to live ARGO float data through the Argovis API. Provide accurate, educational, and engaging responses about ocean science."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ]
            
            payload = {
                "model": self.mistral_model,
                "messages": messages,
                "max_tokens": 1000,
                "temperature": 0.7
            }
            
            self.logger.info(f"Mistral API request to: {self.mistral_base_url}/chat/completions")
            
            response = requests.post(
                f"{self.mistral_base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            self.logger.info(f"Mistral API response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    ai_response = result["choices"][0]["message"]["content"]
                    self.logger.info("Mistral AI response received successfully")
                    return ai_response
                else:
                    self.logger.error("Invalid response format from Mistral API")
                    return "I received an invalid response from the AI service. Please try again."
            else:
                self.logger.error(f"Mistral API error: {response.status_code} - {response.text}")
                return f"I have access to live ocean data but my AI processing is temporarily unavailable. Please try again in a moment."
                
        except requests.exceptions.Timeout:
            self.logger.error("Mistral API request timed out")
            return "The AI service is taking longer than usual to respond. Please try again."
        except requests.exceptions.ConnectionError:
            self.logger.error("Connection error to Mistral API")
            return "I'm having trouble connecting to the AI service. Please check your internet connection and try again."
        except Exception as e:
            self.logger.error(f"Mistral API request failed: {str(e)}")
            return f"I encountered an unexpected error while processing your request. Please try again. Error: {str(e)}"
    
    def _extract_coordinates(self, query: str) -> Optional[tuple]:
        """Extract coordinates from query"""
        patterns = [
            r'(-?\d+\.?\d*)[°\s]*[ns]?\s*,?\s*(-?\d+\.?\d*)[°\s]*[ew]?',
            r'lat(?:itude)?\s*[:\s]\s*(-?\d+\.?\d*)\s*,?\s*lon(?:gitude)?\s*[:\s]\s*(-?\d+\.?\d*)'
        ]
        
        for pattern in patterns:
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
        """Get bounds for named regions"""
        regions = {
            'indian ocean': {'lat_min': -40, 'lat_max': 30, 'lon_min': 20, 'lon_max': 120},
            'pacific ocean': {'lat_min': -60, 'lat_max': 60, 'lon_min': 120, 'lon_max': -70},
            'atlantic ocean': {'lat_min': -60, 'lat_max': 70, 'lon_min': -80, 'lon_max': 20},
            'arabian sea': {'lat_min': 0, 'lat_max': 30, 'lon_min': 50, 'lon_max': 80},
            'bay of bengal': {'lat_min': 5, 'lat_max': 25, 'lon_min': 80, 'lon_max': 100},
            'mediterranean': {'lat_min': 30, 'lat_max': 46, 'lon_min': -6, 'lon_max': 36}
        }
        
        for region_name, bounds in regions.items():
            if region_name in query:
                return bounds
        return None
    
    def _extract_platform_ids(self, query: str) -> Optional[List[str]]:
        """Extract platform IDs from query"""
        patterns = [r'float\s+(\d{7})', r'platform\s+(\d{7})', r'\b(\d{7})\b']
        
        platform_ids = []
        for pattern in patterns:
            matches = re.findall(pattern, query, re.IGNORECASE)
            platform_ids.extend(matches)
        
        return list(set(platform_ids)) if platform_ids else None