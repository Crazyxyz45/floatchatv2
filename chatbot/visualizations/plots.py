import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional

class ArgoPlotter:
    """Creates visualizations for ARGO ocean data"""
    
    def __init__(self):
        self.color_schemes = {
            'temperature': 'RdYlBu_r',
            'salinity': 'Viridis',
            'oxygen': 'Blues',
            'chlorophyll': 'Greens',
            'default': 'Viridis'
        }
    
    def create_plot(self, data: Dict[str, Any], plot_type: str = 'scatter') -> go.Figure:
        """Create appropriate plot based on data and type"""
        if not data:
            return self._create_empty_plot()
        
        plot_methods = {
            'scatter': self._create_scatter_plot,
            'scatter_mapbox': self._create_map_plot,
            'line': self._create_profile_plot,
            'heatmap': self._create_heatmap,
            'trajectory': self._create_trajectory_plot
        }
        
        method = plot_methods.get(plot_type, self._create_scatter_plot)
        return method(data)
    
    def _create_scatter_plot(self, data: Dict) -> go.Figure:
        """Create scatter plot"""
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=data.get('x', []),
            y=data.get('y', []),
            mode='markers',
            marker=dict(
                size=8,
                color=data.get('z', []),
                colorscale='Viridis',
                showscale=True
            ),
            text=data.get('labels', []),
            hovertemplate='<b>%{text}</b><br>X: %{x}<br>Y: %{y}<br>Value: %{marker.color}<extra></extra>'
        ))
        
        fig.update_layout(
            title='ARGO Data Visualization',
            xaxis_title='Longitude',
            yaxis_title='Latitude',
            template='plotly_white'
        )
        
        return fig
    
    def _create_map_plot(self, data: Dict) -> go.Figure:
        """Create map visualization"""
        df = pd.DataFrame({
            'lat': data.get('y', []),
            'lon': data.get('x', []),
            'value': data.get('z', []),
            'label': data.get('labels', [])
        })
        
        fig = px.scatter_mapbox(
            df,
            lat='lat',
            lon='lon',
            color='value',
            size_max=15,
            zoom=3,
            mapbox_style='open-street-map',
            title='ARGO Float Locations',
            hover_data=['label'],
            color_continuous_scale='Viridis'
        )
        
        fig.update_layout(height=600)
        return fig
    
    def _create_profile_plot(self, data: Dict) -> go.Figure:
        """Create depth profile plot"""
        fig = go.Figure()
        
        # Assuming data has depth and parameter values
        depths = data.get('depth', [])
        values = data.get('values', data.get('z', []))
        
        fig.add_trace(go.Scatter(
            x=values,
            y=depths,
            mode='lines+markers',
            name='Profile',
            line=dict(width=3),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            title='Ocean Profile',
            xaxis_title='Parameter Value',
            yaxis_title='Depth (m)',
            yaxis=dict(autorange='reversed'),  # Depth increases downward
            template='plotly_white'
        )
        
        return fig
    
    def _create_heatmap(self, data: Dict) -> go.Figure:
        """Create heatmap visualization"""
        # Create sample heatmap data
        z_data = np.random.rand(10, 10) * 30  # Sample temperature data
        
        fig = go.Figure(data=go.Heatmap(
            z=z_data,
            colorscale='RdYlBu_r',
            hoverongaps=False
        ))
        
        fig.update_layout(
            title='Ocean Parameter Heatmap',
            xaxis_title='Longitude Grid',
            yaxis_title='Latitude Grid',
            template='plotly_white'
        )
        
        return fig
    
    def _create_trajectory_plot(self, data: Dict) -> go.Figure:
        """Create float trajectory plot"""
        fig = go.Figure()
        
        lats = data.get('y', [])
        lons = data.get('x', [])
        
        # Add trajectory line
        fig.add_trace(go.Scattermapbox(
            lat=lats,
            lon=lons,
            mode='lines+markers',
            marker=dict(size=8, color='red'),
            line=dict(width=2, color='blue'),
            name='Float Trajectory'
        ))
        
        fig.update_layout(
            mapbox=dict(
                style='open-street-map',
                center=dict(lat=np.mean(lats) if lats else 0, 
                           lon=np.mean(lons) if lons else 0),
                zoom=5
            ),
            title='ARGO Float Trajectory',
            height=600
        )
        
        return fig
    
    def _create_empty_plot(self) -> go.Figure:
        """Create empty plot when no data available"""
        fig = go.Figure()
        
        fig.add_annotation(
            text="No data available for visualization",
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=16)
        )
        
        fig.update_layout(
            title='ARGO Data Visualization',
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def create_comparison_plot(self, data1: Dict, data2: Dict, labels: List[str]) -> go.Figure:
        """Create comparison plot for two datasets"""
        fig = make_subplots(
            rows=1, cols=2,
            subplot_titles=labels,
            specs=[[{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Add first dataset
        fig.add_trace(
            go.Scatter(x=data1.get('x', []), y=data1.get('y', []), 
                      mode='markers', name=labels[0]),
            row=1, col=1
        )
        
        # Add second dataset
        fig.add_trace(
            go.Scatter(x=data2.get('x', []), y=data2.get('y', []), 
                      mode='markers', name=labels[1]),
            row=1, col=2
        )
        
        fig.update_layout(
            title='Data Comparison',
            template='plotly_white',
            height=500
        )
        
        return fig