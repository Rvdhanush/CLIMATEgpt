import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime, timedelta
import requests
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataAgent:
    """
    Data Agent responsible for retrieving and processing climate and sustainability data
    from various sources including vector database, APIs, and local datasets.
    """
    
    def __init__(self, rag_system):
        self.rag_system = rag_system
        self.api_endpoints = {
            'world_bank': 'https://api.worldbank.org/v2/country/{country}/indicator/{indicator}?format=json&date=2010:2023',
            'noaa': 'https://www.ncei.noaa.gov/data/global-summary-of-the-day/access/',
            'ipcc': 'https://www.ipcc.ch/reports/'
        }
        
        # Sample climate datasets for demonstration
        self.sample_datasets = self._load_sample_datasets()
    
    def _load_sample_datasets(self) -> Dict[str, pd.DataFrame]:
        """Load sample climate datasets for demonstration."""
        datasets = {}
        
        # Sample temperature data
        years = range(1990, 2024)
        countries = ['Global', 'India', 'China', 'USA', 'Germany', 'Brazil']
        
        temp_data = []
        for country in countries:
            base_temp = 14.0 + np.random.normal(0, 0.5)  # Base temperature with variation
            for year in years:
                # Simulate warming trend
                warming = (year - 1990) * 0.02  # 0.02°C per year
                noise = np.random.normal(0, 0.3)
                temp = base_temp + warming + noise
                
                temp_data.append({
                    'year': year,
                    'country': country,
                    'temperature_celsius': round(temp, 2),
                    'anomaly': round(temp - 14.0, 2)
                })
        
        datasets['temperature'] = pd.DataFrame(temp_data)
        
        # Sample renewable energy data
        renewable_data = []
        for country in countries[1:]:  # Exclude Global
            base_capacity = np.random.uniform(10, 100)  # GW
            for year in range(2010, 2024):
                growth_rate = np.random.uniform(0.05, 0.25)  # 5-25% annual growth
                capacity = base_capacity * (1 + growth_rate) ** (year - 2010)
                
                renewable_data.append({
                    'year': year,
                    'country': country,
                    'solar_capacity_gw': round(capacity * np.random.uniform(0.3, 0.7), 2),
                    'wind_capacity_gw': round(capacity * np.random.uniform(0.2, 0.5), 2),
                    'hydro_capacity_gw': round(capacity * np.random.uniform(0.1, 0.3), 2),
                    'total_renewable_gw': round(capacity, 2)
                })
        
        datasets['renewable_energy'] = pd.DataFrame(renewable_data)
        
        # Sample emissions data
        emissions_data = []
        for country in countries[1:]:  # Exclude Global
            base_emissions = np.random.uniform(100, 2000)  # Mt CO2
            for year in range(2010, 2024):
                # Simulate emission trends (some decreasing, some increasing)
                trend = np.random.uniform(-0.02, 0.01)  # -2% to +1% annual change
                emissions = base_emissions * (1 + trend) ** (year - 2010)
                
                emissions_data.append({
                    'year': year,
                    'country': country,
                    'co2_emissions_mt': round(emissions, 2),
                    'per_capita_emissions': round(emissions / np.random.uniform(10, 1400), 2)  # Per capita
                })
        
        datasets['emissions'] = pd.DataFrame(emissions_data)
        
        # Sample sea level rise data
        sea_level_data = []
        base_level = 0  # mm
        for year in range(1990, 2024):
            # Simulate sea level rise trend
            rise_rate = 3.3  # mm/year (realistic rate)
            years_since_1990 = year - 1990
            level = base_level + (rise_rate * years_since_1990) + np.random.normal(0, 5)
            
            sea_level_data.append({
                'year': year,
                'global_mean_sea_level_mm': round(level, 1),
                'anomaly_mm': round(level, 1)
            })
        
        datasets['sea_level'] = pd.DataFrame(sea_level_data)
        
        return datasets
    
    def retrieve_documents(
        self,
        query: str,
        top_k: int = 5,
        similarity_threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents from the vector database.
        
        Args:
            query: The search query
            top_k: Number of top documents to retrieve
            similarity_threshold: Minimum similarity score
            
        Returns:
            List of relevant documents with metadata
        """
        try:
            # Search vector database
            results = self.rag_system.search(
                query=query,
                top_k=top_k,
                similarity_threshold=similarity_threshold
            )
            
            # If no results from vector DB, try to load sample data
            if not results:
                logger.info("No results from vector database, loading sample data")
                self.rag_system.load_sample_data()
                results = self.rag_system.search(
                    query=query,
                    top_k=top_k,
                    similarity_threshold=similarity_threshold
                )
            
            return results
            
        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}")
            return []
    
    def get_climate_data(
        self,
        data_type: str,
        countries: Optional[List[str]] = None,
        years: Optional[Tuple[int, int]] = None,
        metrics: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """
        Get climate data from sample datasets.
        
        Args:
            data_type: Type of data ('temperature', 'renewable_energy', 'emissions', 'sea_level')
            countries: List of countries to filter by
            years: Tuple of (start_year, end_year)
            metrics: List of specific metrics to include
            
        Returns:
            Filtered DataFrame with climate data
        """
        try:
            if data_type not in self.sample_datasets:
                logger.warning(f"Unknown data type: {data_type}")
                return pd.DataFrame()
            
            df = self.sample_datasets[data_type].copy()
            
            # Filter by countries
            if countries and 'country' in df.columns:
                df = df[df['country'].isin(countries)]
            
            # Filter by years
            if years and 'year' in df.columns:
                start_year, end_year = years
                df = df[(df['year'] >= start_year) & (df['year'] <= end_year)]
            
            # Select specific metrics
            if metrics:
                available_cols = [col for col in metrics if col in df.columns]
                if available_cols:
                    df = df[['year', 'country'] + available_cols] if 'country' in df.columns else df[['year'] + available_cols]
            
            return df
            
        except Exception as e:
            logger.error(f"Error getting climate data: {str(e)}")
            return pd.DataFrame()
    
    def compare_countries(
        self,
        countries: List[str],
        metric: str,
        data_type: str = 'temperature'
    ) -> Dict[str, Any]:
        """
        Compare countries on a specific metric.
        
        Args:
            countries: List of countries to compare
            metric: The metric to compare
            data_type: Type of data to analyze
            
        Returns:
            Comparison results with statistics
        """
        try:
            df = self.get_climate_data(data_type, countries=countries)
            
            if df.empty:
                return {'error': 'No data available for comparison'}
            
            comparison = {}
            
            for country in countries:
                country_data = df[df['country'] == country]
                if not country_data.empty and metric in country_data.columns:
                    comparison[country] = {
                        'latest_value': float(country_data[metric].iloc[-1]),
                        'average': float(country_data[metric].mean()),
                        'trend': self._calculate_trend(country_data[metric]),
                        'year_range': (int(country_data['year'].min()), int(country_data['year'].max()))
                    }
            
            # Calculate rankings
            if comparison:
                sorted_countries = sorted(
                    comparison.items(),
                    key=lambda x: x[1]['latest_value'],
                    reverse=True
                )
                
                comparison['ranking'] = {
                    country: rank + 1 
                    for rank, (country, _) in enumerate(sorted_countries)
                }
            
            return comparison
            
        except Exception as e:
            logger.error(f"Error comparing countries: {str(e)}")
            return {'error': str(e)}
    
    def _calculate_trend(self, series: pd.Series) -> str:
        """Calculate trend direction for a time series."""
        if len(series) < 2:
            return 'insufficient_data'
        
        # Simple linear trend calculation
        x = np.arange(len(series))
        y = series.values
        slope = np.polyfit(x, y, 1)[0]
        
        if slope > 0.1:
            return 'increasing'
        elif slope < -0.1:
            return 'decreasing'
        else:
            return 'stable'
    
    def get_projection_data(
        self,
        scenario: str = 'RCP4.5',
        metric: str = 'temperature',
        year: int = 2050
    ) -> Dict[str, Any]:
        """
        Get climate projection data for a specific scenario and year.
        
        Args:
            scenario: Climate scenario (RCP2.6, RCP4.5, RCP8.5)
            metric: The metric to project
            year: Target year for projection
            
        Returns:
            Projection data with confidence intervals
        """
        try:
            # This is a simplified projection - in reality, you'd use actual climate models
            base_data = self.get_climate_data('temperature')
            
            if base_data.empty:
                return {'error': 'No base data available for projections'}
            
            # Get latest data point
            latest_data = base_data[base_data['year'] == base_data['year'].max()]
            
            projections = {}
            
            for _, row in latest_data.iterrows():
                country = row['country']
                current_temp = row['temperature_celsius']
                
                # Simplified projection based on scenario
                if scenario == 'RCP2.6':
                    warming_rate = 0.5  # °C per decade
                elif scenario == 'RCP4.5':
                    warming_rate = 0.8  # °C per decade
                elif scenario == 'RCP8.5':
                    warming_rate = 1.2  # °C per decade
                else:
                    warming_rate = 0.8  # Default
                
                years_ahead = year - row['year']
                projected_temp = current_temp + (warming_rate * years_ahead / 10)
                
                projections[country] = {
                    'current_temperature': current_temp,
                    'projected_temperature': round(projected_temp, 2),
                    'warming': round(projected_temp - current_temp, 2),
                    'scenario': scenario,
                    'year': year,
                    'confidence': 'medium'  # Simplified confidence
                }
            
            return projections
            
        except Exception as e:
            logger.error(f"Error getting projection data: {str(e)}")
            return {'error': str(e)}
    
    def get_policy_effectiveness_data(
        self,
        policy_type: str,
        countries: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Get data on policy effectiveness for different climate policies.
        
        Args:
            policy_type: Type of policy ('carbon_pricing', 'renewable_standards', 'energy_efficiency')
            countries: List of countries to analyze
            
        Returns:
            Policy effectiveness data
        """
        try:
            # Sample policy effectiveness data
            policy_data = {
                'carbon_pricing': {
                    'description': 'Carbon pricing mechanisms (taxes and ETS)',
                    'effectiveness': {
                        'emission_reduction': '5-15% in first 3 years',
                        'cost_effectiveness': 'High',
                        'political_acceptability': 'Medium',
                        'implementation_time': '1-2 years'
                    },
                    'examples': [
                        {'country': 'Sweden', 'reduction': '25%', 'price': '$137/tCO2'},
                        {'country': 'British Columbia', 'reduction': '5-15%', 'price': '$30/tCO2'},
                        {'country': 'EU ETS', 'reduction': '10%', 'price': '$50/tCO2'}
                    ]
                },
                'renewable_standards': {
                    'description': 'Renewable portfolio standards and feed-in tariffs',
                    'effectiveness': {
                        'renewable_growth': '20-40% increase in 5 years',
                        'cost_effectiveness': 'Medium',
                        'political_acceptability': 'High',
                        'implementation_time': '2-3 years'
                    },
                    'examples': [
                        {'country': 'Germany', 'renewable_share': '46%', 'policy': 'Feed-in tariff'},
                        {'country': 'California', 'renewable_share': '33%', 'policy': 'RPS'},
                        {'country': 'Denmark', 'renewable_share': '50%', 'policy': 'Wind targets'}
                    ]
                },
                'energy_efficiency': {
                    'description': 'Energy efficiency standards and programs',
                    'effectiveness': {
                        'energy_savings': '10-30% reduction in energy use',
                        'cost_effectiveness': 'Very High',
                        'political_acceptability': 'Very High',
                        'implementation_time': '1-5 years'
                    },
                    'examples': [
                        {'country': 'Japan', 'savings': '20%', 'policy': 'Top Runner'},
                        {'country': 'EU', 'savings': '15%', 'policy': 'Eco-design'},
                        {'country': 'California', 'savings': '25%', 'policy': 'Building codes'}
                    ]
                }
            }
            
            if policy_type not in policy_data:
                return {'error': f'Unknown policy type: {policy_type}'}
            
            result = policy_data[policy_type].copy()
            
            # Filter by countries if specified
            if countries and 'examples' in result:
                result['examples'] = [
                    ex for ex in result['examples'] 
                    if ex['country'] in countries
                ]
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting policy effectiveness data: {str(e)}")
            return {'error': str(e)}
    
    def get_data_summary(self) -> Dict[str, Any]:
        """Get a summary of available data."""
        summary = {
            'datasets': list(self.sample_datasets.keys()),
            'total_records': sum(len(df) for df in self.sample_datasets.values()),
            'countries': [],
            'years': [],
            'metrics': {}
        }
        
        # Extract countries and years from datasets
        all_countries = set()
        all_years = set()
        
        for name, df in self.sample_datasets.items():
            if 'country' in df.columns:
                all_countries.update(df['country'].unique())
            if 'year' in df.columns:
                all_years.update(df['year'].unique())
            
            summary['metrics'][name] = list(df.columns)
        
        summary['countries'] = sorted(list(all_countries))
        summary['years'] = sorted(list(all_years))
        
        return summary
