import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ClimateVisualizer:
    """
    Climate data visualization utilities using Plotly.
    """
    
    def __init__(self):
        self.color_palettes = {
            'climate': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'],
            'temperature': ['#2166ac', '#4393c3', '#92c5de', '#d1e5f0', '#f7f7f7', '#fddbc7', '#f4a582', '#d6604d', '#b2182b'],
            'emissions': ['#2ca02c', '#ff7f0e', '#d62728', '#9467bd', '#8c564b'],
            'renewable': ['#2ca02c', '#1f77b4', '#ff7f0e', '#d62728', '#9467bd']
        }
    
    def create_temperature_trend_chart(
        self,
        data: pd.DataFrame,
        countries: Optional[List[str]] = None,
        title: str = "Global Temperature Trends"
    ) -> go.Figure:
        """Create a temperature trend chart."""
        try:
            if data.empty:
                return self._create_empty_chart("No temperature data available")
            
            # Filter by countries if specified
            if countries and 'country' in data.columns:
                data = data[data['country'].isin(countries)]
            
            # Create the chart
            fig = px.line(
                data,
                x='year',
                y='temperature_celsius',
                color='country' if 'country' in data.columns else None,
                title=title,
                labels={
                    'year': 'Year',
                    'temperature_celsius': 'Temperature (°C)',
                    'country': 'Country/Region'
                }
            )
            
            # Update layout
            fig.update_layout(
                xaxis_title="Year",
                yaxis_title="Temperature (°C)",
                hovermode='x unified',
                template='plotly_white',
                height=500
            )
            
            # Add trend line
            if len(data) > 1:
                z = np.polyfit(data['year'], data['temperature_celsius'], 1)
                p = np.poly1d(z)
                fig.add_trace(go.Scatter(
                    x=data['year'],
                    y=p(data['year']),
                    mode='lines',
                    name='Trend',
                    line=dict(dash='dash', color='red', width=2)
                ))
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating temperature chart: {str(e)}")
            return self._create_error_chart(str(e))
    
    def create_emissions_comparison_chart(
        self,
        data: pd.DataFrame,
        countries: Optional[List[str]] = None,
        title: str = "CO2 Emissions by Country"
    ) -> go.Figure:
        """Create an emissions comparison chart."""
        try:
            if data.empty:
                return self._create_empty_chart("No emissions data available")
            
            # Filter by countries if specified
            if countries and 'country' in data.columns:
                data = data[data['country'].isin(countries)]
            
            # Get latest year data for comparison
            latest_year = data['year'].max()
            latest_data = data[data['year'] == latest_year]
            
            # Create bar chart
            fig = px.bar(
                latest_data,
                x='country',
                y='co2_emissions_mt',
                title=f"{title} ({latest_year})",
                labels={
                    'country': 'Country',
                    'co2_emissions_mt': 'CO2 Emissions (Mt)'
                },
                color='co2_emissions_mt',
                color_continuous_scale='Reds'
            )
            
            # Update layout
            fig.update_layout(
                xaxis_title="Country",
                yaxis_title="CO2 Emissions (Mt CO₂)",
                template='plotly_white',
                height=500,
                showlegend=False
            )
            
            # Rotate x-axis labels
            fig.update_xaxes(tickangle=45)
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating emissions chart: {str(e)}")
            return self._create_error_chart(str(e))
    
    def create_renewable_energy_chart(
        self,
        data: pd.DataFrame,
        countries: Optional[List[str]] = None,
        title: str = "Renewable Energy Capacity"
    ) -> go.Figure:
        """Create a renewable energy capacity chart."""
        try:
            if data.empty:
                return self._create_empty_chart("No renewable energy data available")
            
            # Filter by countries if specified
            if countries and 'country' in data.columns:
                data = data[data['country'].isin(countries)]
            
            # Melt data for stacked area chart
            renewable_cols = ['solar_capacity_gw', 'wind_capacity_gw', 'hydro_capacity_gw']
            available_cols = [col for col in renewable_cols if col in data.columns]
            
            if not available_cols:
                return self._create_empty_chart("No renewable energy capacity data available")
            
            # Create stacked area chart
            fig = go.Figure()
            
            colors = ['#2ca02c', '#1f77b4', '#ff7f0e']
            labels = ['Solar', 'Wind', 'Hydro']
            
            for i, (col, label) in enumerate(zip(available_cols, labels)):
                fig.add_trace(go.Scatter(
                    x=data['year'],
                    y=data[col],
                    mode='lines',
                    fill='tonexty' if i > 0 else 'tozeroy',
                    name=label,
                    line=dict(color=colors[i]),
                    stackgroup='one'
                ))
            
            # Update layout
            fig.update_layout(
                title=title,
                xaxis_title="Year",
                yaxis_title="Capacity (GW)",
                template='plotly_white',
                height=500,
                hovermode='x unified'
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating renewable energy chart: {str(e)}")
            return self._create_error_chart(str(e))
    
    def create_sea_level_rise_chart(
        self,
        data: pd.DataFrame,
        title: str = "Global Sea Level Rise"
    ) -> go.Figure:
        """Create a sea level rise chart."""
        try:
            if data.empty:
                return self._create_empty_chart("No sea level data available")
            
            # Create line chart
            fig = px.line(
                data,
                x='year',
                y='global_mean_sea_level_mm',
                title=title,
                labels={
                    'year': 'Year',
                    'global_mean_sea_level_mm': 'Sea Level (mm)'
                }
            )
            
            # Update layout
            fig.update_layout(
                xaxis_title="Year",
                yaxis_title="Global Mean Sea Level (mm)",
                template='plotly_white',
                height=500,
                hovermode='x unified'
            )
            
            # Add trend line
            if len(data) > 1:
                z = np.polyfit(data['year'], data['global_mean_sea_level_mm'], 1)
                p = np.poly1d(z)
                fig.add_trace(go.Scatter(
                    x=data['year'],
                    y=p(data['year']),
                    mode='lines',
                    name='Trend',
                    line=dict(dash='dash', color='red', width=2)
                ))
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating sea level chart: {str(e)}")
            return self._create_error_chart(str(e))
    
    def create_simulation_results_chart(
        self,
        simulation_result: Dict[str, Any],
        chart_type: str = 'line'
    ) -> go.Figure:
        """Create a chart from simulation results."""
        try:
            sim_type = simulation_result.get('simulation_type', 'unknown')
            
            if sim_type == 'emission_reduction':
                return self._create_emission_reduction_chart(simulation_result)
            elif sim_type == 'renewable_adoption':
                return self._create_renewable_adoption_chart(simulation_result)
            elif sim_type == 'temperature_projection':
                return self._create_temperature_projection_chart(simulation_result)
            elif sim_type == 'sea_level_rise':
                return self._create_sea_level_rise_chart(simulation_result)
            else:
                return self._create_general_simulation_chart(simulation_result)
                
        except Exception as e:
            logger.error(f"Error creating simulation chart: {str(e)}")
            return self._create_error_chart(str(e))
    
    def _create_emission_reduction_chart(self, result: Dict[str, Any]) -> go.Figure:
        """Create chart for emission reduction simulation."""
        time_series = result.get('emissions', {}).get('time_series', [])
        
        if not time_series:
            return self._create_empty_chart("No time series data available")
        
        years = [item['year'] for item in time_series]
        emissions = [item['emissions'] for item in time_series]
        reductions = [item['reduction'] for item in time_series]
        
        fig = go.Figure()
        
        # Add emissions line
        fig.add_trace(go.Scatter(
            x=years,
            y=emissions,
            mode='lines+markers',
            name='Emissions (Mt CO₂)',
            line=dict(color='#d62728', width=3)
        ))
        
        # Add reduction line
        fig.add_trace(go.Scatter(
            x=years,
            y=reductions,
            mode='lines+markers',
            name='Reduction (Mt CO₂)',
            line=dict(color='#2ca02c', width=3),
            yaxis='y2'
        ))
        
        # Update layout
        fig.update_layout(
            title=f"Emission Reduction Simulation: {result.get('scenario', 'Unknown')}",
            xaxis_title="Year",
            yaxis_title="Emissions (Mt CO₂)",
            yaxis2=dict(
                title="Reduction (Mt CO₂)",
                overlaying="y",
                side="right"
            ),
            template='plotly_white',
            height=500
        )
        
        return fig
    
    def _create_renewable_adoption_chart(self, result: Dict[str, Any]) -> go.Figure:
        """Create chart for renewable adoption simulation."""
        renewable = result.get('renewable_energy', {})
        years = renewable.get('years', [])
        adoption_curve = renewable.get('adoption_curve', [])
        
        if not years or not adoption_curve:
            return self._create_empty_chart("No adoption data available")
        
        fig = go.Figure()
        
        # Add adoption curve
        fig.add_trace(go.Scatter(
            x=years,
            y=[x * 100 for x in adoption_curve],  # Convert to percentage
            mode='lines+markers',
            name='Renewable Share (%)',
            line=dict(color='#2ca02c', width=3),
            fill='tozeroy'
        ))
        
        # Add target line
        target_share = renewable.get('target_share', 0) * 100
        fig.add_hline(
            y=target_share,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Target: {target_share:.1f}%"
        )
        
        # Update layout
        fig.update_layout(
            title=f"Renewable Energy Adoption: {result.get('scenario', 'Unknown')}",
            xaxis_title="Year",
            yaxis_title="Renewable Energy Share (%)",
            template='plotly_white',
            height=500
        )
        
        return fig
    
    def _create_temperature_projection_chart(self, result: Dict[str, Any]) -> go.Figure:
        """Create chart for temperature projection simulation."""
        temp = result.get('temperature', {})
        years = temp.get('years', [])
        temperatures = temp.get('time_series', [])
        
        if not years or not temperatures:
            return self._create_empty_chart("No temperature projection data available")
        
        fig = go.Figure()
        
        # Add temperature line
        fig.add_trace(go.Scatter(
            x=years,
            y=temperatures,
            mode='lines+markers',
            name='Projected Temperature (°C)',
            line=dict(color='#ff7f0e', width=3)
        ))
        
        # Add current temperature line
        current_temp = temp.get('current', 0)
        fig.add_hline(
            y=current_temp,
            line_dash="dash",
            line_color="blue",
            annotation_text=f"Current: {current_temp:.1f}°C"
        )
        
        # Update layout
        fig.update_layout(
            title=f"Temperature Projection: {result.get('scenario', 'Unknown')}",
            xaxis_title="Year",
            yaxis_title="Temperature (°C)",
            template='plotly_white',
            height=500
        )
        
        return fig
    
    def _create_sea_level_rise_chart(self, result: Dict[str, Any]) -> go.Figure:
        """Create chart for sea level rise simulation."""
        sea_level = result.get('sea_level', {})
        years = sea_level.get('years', [])
        levels = sea_level.get('time_series', [])
        
        if not years or not levels:
            return self._create_empty_chart("No sea level data available")
        
        fig = go.Figure()
        
        # Add sea level line
        fig.add_trace(go.Scatter(
            x=years,
            y=levels,
            mode='lines+markers',
            name='Sea Level (mm)',
            line=dict(color='#1f77b4', width=3),
            fill='tozeroy'
        ))
        
        # Update layout
        fig.update_layout(
            title=f"Sea Level Rise Projection: {result.get('scenario', 'Unknown')}",
            xaxis_title="Year",
            yaxis_title="Sea Level Rise (mm)",
            template='plotly_white',
            height=500
        )
        
        return fig
    
    def _create_general_simulation_chart(self, result: Dict[str, Any]) -> go.Figure:
        """Create a general simulation chart."""
        return self._create_empty_chart("Simulation results visualization not available for this type")
    
    def _create_empty_chart(self, message: str) -> go.Figure:
        """Create an empty chart with a message."""
        fig = go.Figure()
        fig.add_annotation(
            text=message,
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False, font_size=16
        )
        fig.update_layout(
            xaxis={'visible': False},
            yaxis={'visible': False},
            template='plotly_white',
            height=300
        )
        return fig
    
    def _create_error_chart(self, error_message: str) -> go.Figure:
        """Create an error chart."""
        fig = go.Figure()
        fig.add_annotation(
            text=f"Error: {error_message}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False, font_size=14, font_color='red'
        )
        fig.update_layout(
            xaxis={'visible': False},
            yaxis={'visible': False},
            template='plotly_white',
            height=300
        )
        return fig

def create_climate_charts() -> go.Figure:
    """Create sample climate charts for demonstration."""
    try:
        # Create sample data
        years = list(range(1990, 2024))
        countries = ['Global', 'India', 'China', 'USA', 'Germany']
        
        # Sample temperature data
        temp_data = []
        for country in countries:
            base_temp = 14.0 + np.random.normal(0, 0.5)
            for year in years:
                warming = (year - 1990) * 0.02
                noise = np.random.normal(0, 0.3)
                temp = base_temp + warming + noise
                temp_data.append({
                    'year': year,
                    'country': country,
                    'temperature_celsius': round(temp, 2)
                })
        
        df = pd.DataFrame(temp_data)
        
        # Create visualizer
        visualizer = ClimateVisualizer()
        
        # Create temperature chart
        fig = visualizer.create_temperature_trend_chart(
            df,
            countries=['Global', 'India', 'China'],
            title="Global Temperature Trends (Sample Data)"
        )
        
        return fig
        
    except Exception as e:
        logger.error(f"Error creating sample charts: {str(e)}")
        # Return empty chart
        visualizer = ClimateVisualizer()
        return visualizer._create_empty_chart("Error creating charts")
