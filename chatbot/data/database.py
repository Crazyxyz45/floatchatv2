from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from typing import List, Dict, Optional
import pandas as pd
from datetime import datetime

from config.settings import settings

Base = declarative_base()

class ArgoProfile(Base):
    """ARGO profile data model"""
    __tablename__ = 'argo_profiles'
    
    id = Column(Integer, primary_key=True)
    float_id = Column(String(50), nullable=False)
    cycle_number = Column(Integer)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    date = Column(DateTime, nullable=False)
    temperature = Column(Float)
    salinity = Column(Float)
    pressure = Column(Float)
    depth = Column(Float)
    oxygen = Column(Float)
    ph = Column(Float)
    chlorophyll = Column(Float)
    quality_flag = Column(String(10))

class DatabaseManager:
    """Manages database connections and queries"""
    
    def __init__(self):
        self.engine = None
        self.Session = None
        self._initialize_db()
    
    def _initialize_db(self):
        """Initialize database connection"""
        try:
            self.engine = create_engine(settings.database_url)
            self.Session = sessionmaker(bind=self.engine)
            Base.metadata.create_all(self.engine)
        except Exception as e:
            print(f"Database initialization error: {e}")
    
    def query_profiles(self, 
                      lat_range: Optional[tuple] = None,
                      lon_range: Optional[tuple] = None,
                      date_range: Optional[tuple] = None,
                      parameters: Optional[List[str]] = None,
                      limit: int = 1000) -> List[Dict]:
        """Query ARGO profiles with filters"""
        
        # Mock data for demonstration
        mock_data = []
        for i in range(min(limit, 50)):
            mock_data.append({
                'float_id': f'290{1000 + i}',
                'latitude': 15.0 + (i * 0.1),
                'longitude': 68.0 + (i * 0.1),
                'temperature': 25.0 + (i * 0.2),
                'salinity': 35.0 + (i * 0.05),
                'depth': i * 10,
                'date': f'2023-03-{15 + (i % 15):02d}'
            })
        
        return mock_data
    
    def get_float_trajectory(self, float_id: str) -> List[Dict]:
        """Get trajectory data for a specific float"""
        # Mock trajectory data
        return [
            {'latitude': 15.0, 'longitude': 68.0, 'date': '2023-01-01'},
            {'latitude': 15.1, 'longitude': 68.1, 'date': '2023-01-15'},
            {'latitude': 15.2, 'longitude': 68.2, 'date': '2023-02-01'}
        ]