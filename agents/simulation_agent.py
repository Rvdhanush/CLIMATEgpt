import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
import logging
from datetime import datetime, timedelta
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimulationAgent:
    """
    Simulation Agent responsible for running what-if scenarios and climate simulations.
    Provides simplified climate and policy impact modeling.
    """
    
    def __init__(self):
        # Climate models will be implemented as needed
        self.climate_models = {}
        
        # Model parameters (simplified)
        self.parameters = {
            'temperature': {
                'base_warming_rate': 0.02,  # °C per year
                'climate_sensitivity': 3.0,  # °C per CO2 doubling
                'co2_doubling_threshold': 560  # ppm
            },
            'emissions': {
                'current_global_emissions': 40000,  # Mt CO2/year
                'population_growth_rate': 0.01,  # 1% per year
                'gdp_emissions_intensity': 0.3  # kg CO2 per $ GDP
            },
            'sea_level': {
                'current_rise_rate': 3.3,  # mm/year
                'thermal_expansion_factor': 0.4,
                'ice_melt_factor': 0.6
            },
            'renewable_energy': {
                'current_share': 0.28,  # 28% globally
                'learning_rate': 0.15,  # 15% cost reduction per doubling
                'max_potential': 0.95  # 95% maximum share
            }
        }
    
    def run_simulation(
        self,
        query: str,
        relevant_docs: List[Dict[str, Any]],
        scenario_params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Run a climate simulation based on the query and relevant documents.
        
        Args:
            query: The user's simulation query
            relevant_docs: Relevant documents from retrieval
            scenario_params: Additional scenario parameters
            
        Returns:
            Simulation results with projections and analysis
        """
        try:
            # Parse query to extract simulation parameters
            sim_params = self._parse_simulation_query(query)
            
            # Merge with provided parameters
            if scenario_params:
                sim_params.update(scenario_params)
            
            # Determine simulation type
            sim_type = self._determine_simulation_type(query, sim_params)
            
            # Run appropriate simulation
            if sim_type == 'emission_reduction':
                results = self._simulate_emission_reduction(sim_params)
            elif sim_type == 'renewable_adoption':
                results = self._simulate_renewable_adoption(sim_params)
            elif sim_type == 'temperature_projection':
                results = self._simulate_temperature_projection(sim_params)
            elif sim_type == 'sea_level_rise':
                results = self._simulate_sea_level_rise(sim_params)
            elif sim_type == 'policy_impact':
                results = self._simulate_policy_impact(sim_params)
            else:
                results = self._simulate_general_climate(sim_params)
            
            # Add metadata
            results['simulation_type'] = sim_type
            results['query'] = query
            results['timestamp'] = datetime.now().isoformat()
            results['parameters'] = sim_params
            
            return results
            
        except Exception as e:
            logger.error(f"Error running simulation: {str(e)}")
            return {
                'error': str(e),
                'simulation_type': 'error',
                'query': query
            }
    
    def _parse_simulation_query(self, query: str) -> Dict[str, Any]:
        """Parse simulation parameters from the query."""
        params = {}
        query_lower = query.lower()
        
        # Extract percentage reductions
        import re
        percentage_matches = re.findall(r'(\d+)%', query_lower)
        if percentage_matches:
            params['reduction_percentage'] = float(percentage_matches[0])
        
        # Extract years
        year_matches = re.findall(r'\b(20\d{2})\b', query_lower)
        if year_matches:
            params['target_year'] = int(year_matches[0])
        
        # Extract countries/regions
        countries = []
        country_keywords = ['europe', 'india', 'china', 'usa', 'germany', 'france', 'uk']
        for country in country_keywords:
            if country in query_lower:
                countries.append(country.title())
        
        if countries:
            params['countries'] = countries
        
        # Extract scenarios
        if 'rcp' in query_lower:
            if 'rcp 2.6' in query_lower or 'rcp2.6' in query_lower:
                params['scenario'] = 'RCP2.6'
            elif 'rcp 4.5' in query_lower or 'rcp4.5' in query_lower:
                params['scenario'] = 'RCP4.5'
            elif 'rcp 8.5' in query_lower or 'rcp8.5' in query_lower:
                params['scenario'] = 'RCP8.5'
        
        # Extract policy types
        if 'carbon' in query_lower and 'tax' in query_lower:
            params['policy_type'] = 'carbon_tax'
        elif 'renewable' in query_lower:
            params['policy_type'] = 'renewable_energy'
        elif 'efficiency' in query_lower:
            params['policy_type'] = 'energy_efficiency'
        
        return params
    
    def _determine_simulation_type(self, query: str, params: Dict[str, Any]) -> str:
        """Determine the type of simulation to run."""
        query_lower = query.lower()
        
        if 'reduce' in query_lower and 'emission' in query_lower:
            return 'emission_reduction'
        elif 'renewable' in query_lower or 'solar' in query_lower or 'wind' in query_lower:
            return 'renewable_adoption'
        elif 'temperature' in query_lower or 'warming' in query_lower:
            return 'temperature_projection'
        elif 'sea level' in query_lower or 'sea-level' in query_lower:
            return 'sea_level_rise'
        elif 'policy' in query_lower or 'if' in query_lower:
            return 'policy_impact'
        else:
            return 'general_climate'
    
    def _simulate_emission_reduction(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Simulate the impact of emission reductions."""
        reduction_pct = params.get('reduction_percentage', 20)
        target_year = params.get('target_year', 2050)
        countries = params.get('countries', ['Global'])
        
        # Current emissions (simplified)
        current_emissions = 40000  # Mt CO2/year globally
        
        # Calculate reduced emissions
        reduced_emissions = current_emissions * (1 - reduction_pct / 100)
        
        # Calculate temperature impact (simplified)
        # Based on simplified climate sensitivity
        co2_reduction = current_emissions - reduced_emissions
        cumulative_reduction = co2_reduction * (target_year - 2024)  # Cumulative over time
        
        # Simplified temperature impact calculation
        temp_impact = (cumulative_reduction / 1000000) * 0.001  # Very simplified
        
        # Sea level impact
        sea_level_impact = temp_impact * 2.3  # mm per °C (simplified)
        
        results = {
            'scenario': f'{reduction_pct}% emission reduction by {target_year}',
            'countries': countries,
            'emissions': {
                'current': current_emissions,
                'reduced': reduced_emissions,
                'reduction': co2_reduction,
                'cumulative_reduction': cumulative_reduction
            },
            'climate_impacts': {
                'temperature_reduction': round(temp_impact, 3),
                'sea_level_reduction': round(sea_level_impact, 1),
                'confidence': 'medium'
            },
            'time_series': self._generate_emission_time_series(
                current_emissions, reduced_emissions, target_year
            )
        }
        
        return results
    
    def _simulate_renewable_adoption(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Simulate renewable energy adoption scenarios."""
        target_year = params.get('target_year', 2050)
        countries = params.get('countries', ['Global'])
        
        # Current renewable share
        current_share = 0.28  # 28% globally
        
        # Target share based on scenario
        if 'net zero' in str(params).lower():
            target_share = 0.90
        elif 'ambitious' in str(params).lower():
            target_share = 0.70
        else:
            target_share = 0.50
        
        # Calculate adoption curve (S-curve)
        years = list(range(2024, target_year + 1))
        adoption_curve = []
        
        for year in years:
            progress = (year - 2024) / (target_year - 2024)
            # S-curve: slow start, rapid middle, slow finish
            s_curve = 1 / (1 + np.exp(-10 * (progress - 0.5)))
            share = current_share + (target_share - current_share) * s_curve
            adoption_curve.append(share)
        
        # Calculate emissions reduction from renewables
        fossil_reduction = (target_share - current_share) * 0.3  # 30% of energy is fossil
        emission_reduction = fossil_reduction * 40000  # Mt CO2/year
        
        results = {
            'scenario': f'Renewable energy adoption to {target_share*100:.0f}% by {target_year}',
            'countries': countries,
            'renewable_energy': {
                'current_share': current_share,
                'target_share': target_share,
                'adoption_curve': adoption_curve,
                'years': years
            },
            'emissions_impact': {
                'fossil_reduction': fossil_reduction,
                'emission_reduction': emission_reduction
            },
            'cost_analysis': {
                'levelized_cost_reduction': 0.15,  # 15% cost reduction per year
                'grid_integration_cost': 0.05,  # 5% additional cost
                'net_cost_benefit': 'positive'
            }
        }
        
        return results
    
    def _simulate_temperature_projection(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Simulate temperature projections under different scenarios."""
        scenario = params.get('scenario', 'RCP4.5')
        target_year = params.get('target_year', 2050)
        countries = params.get('countries', ['Global'])
        
        # Scenario-specific warming rates (°C per decade)
        warming_rates = {
            'RCP2.6': 0.3,
            'RCP4.5': 0.5,
            'RCP8.5': 0.8
        }
        
        warming_rate = warming_rates.get(scenario, 0.5)
        
        # Current temperature (simplified)
        current_temp = 14.0  # °C global average
        
        # Project temperature
        years = list(range(2024, target_year + 1))
        temperatures = []
        
        for year in years:
            years_ahead = year - 2024
            temp = current_temp + (warming_rate * years_ahead / 10)
            temperatures.append(temp)
        
        # Calculate impacts
        temp_increase = temperatures[-1] - current_temp
        
        # Simplified impact calculations
        impacts = {
            'heat_waves': f'{int(temp_increase * 10)}% increase in frequency',
            'precipitation': f'{int(temp_increase * 5)}% change in patterns',
            'sea_level': f'{int(temp_increase * 2.3)} mm rise',
            'ecosystems': f'{int(temp_increase * 20)}% species at risk'
        }
        
        results = {
            'scenario': f'Temperature projection under {scenario}',
            'countries': countries,
            'temperature': {
                'current': current_temp,
                'projected': temperatures[-1],
                'increase': temp_increase,
                'time_series': temperatures,
                'years': years
            },
            'impacts': impacts,
            'confidence': 'medium'
        }
        
        return results
    
    def _simulate_sea_level_rise(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Simulate sea level rise under different scenarios."""
        scenario = params.get('scenario', 'RCP4.5')
        target_year = params.get('target_year', 2100)
        
        # Scenario-specific sea level rise rates (mm/year)
        rise_rates = {
            'RCP2.6': 2.0,
            'RCP4.5': 4.0,
            'RCP8.5': 8.0
        }
        
        rise_rate = rise_rates.get(scenario, 4.0)
        
        # Current sea level
        current_level = 0  # mm (anomaly)
        
        # Project sea level
        years = list(range(2024, target_year + 1))
        sea_levels = []
        
        for year in years:
            years_ahead = year - 2024
            level = current_level + (rise_rate * years_ahead)
            sea_levels.append(level)
        
        # Calculate impacts
        total_rise = sea_levels[-1]
        
        # Simplified impact calculations
        impacts = {
            'coastal_flooding': f'{int(total_rise * 0.1)} million people affected',
            'infrastructure_damage': f'${int(total_rise * 1000)} billion globally',
            'ecosystem_loss': f'{int(total_rise * 0.05)}% coastal wetlands lost',
            'displacement': f'{int(total_rise * 0.2)} million people displaced'
        }
        
        results = {
            'scenario': f'Sea level rise under {scenario}',
            'sea_level': {
                'current': current_level,
                'projected': total_rise,
                'rise_rate': rise_rate,
                'time_series': sea_levels,
                'years': years
            },
            'impacts': impacts,
            'confidence': 'medium'
        }
        
        return results
    
    def _simulate_policy_impact(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Simulate the impact of specific climate policies."""
        policy_type = params.get('policy_type', 'carbon_tax')
        target_year = params.get('target_year', 2030)
        countries = params.get('countries', ['Global'])
        
        # Policy-specific parameters
        policy_effects = {
            'carbon_tax': {
                'emission_reduction': 0.15,  # 15% reduction
                'cost_per_tonne': 50,  # $50/tonne CO2
                'revenue_generated': 2000,  # $2 trillion globally
                'implementation_time': 2  # years
            },
            'renewable_energy': {
                'emission_reduction': 0.25,  # 25% reduction
                'cost_per_mwh': 0.05,  # $0.05/kWh additional cost
                'revenue_generated': 0,
                'implementation_time': 5  # years
            },
            'energy_efficiency': {
                'emission_reduction': 0.20,  # 20% reduction
                'cost_per_unit': 0.10,  # 10% additional cost
                'revenue_generated': 0,
                'implementation_time': 3  # years
            }
        }
        
        effects = policy_effects.get(policy_type, policy_effects['carbon_tax'])
        
        # Calculate impacts
        current_emissions = 40000  # Mt CO2/year
        emission_reduction = current_emissions * effects['emission_reduction']
        reduced_emissions = current_emissions - emission_reduction
        
        # Economic impacts
        total_cost = effects['cost_per_tonne'] * emission_reduction if 'cost_per_tonne' in effects else 0
        net_benefit = effects['revenue_generated'] - total_cost
        
        # Climate impacts
        temp_reduction = (emission_reduction / 1000000) * 0.001  # Simplified
        sea_level_reduction = temp_reduction * 2.3
        
        results = {
            'scenario': f'{policy_type.replace("_", " ").title()} policy implementation',
            'countries': countries,
            'policy': {
                'type': policy_type,
                'implementation_time': effects['implementation_time'],
                'cost_per_unit': effects.get('cost_per_tonne', effects.get('cost_per_mwh', 0))
            },
            'emissions': {
                'current': current_emissions,
                'reduced': reduced_emissions,
                'reduction': emission_reduction,
                'reduction_percentage': effects['emission_reduction'] * 100
            },
            'economic': {
                'total_cost': total_cost,
                'revenue': effects['revenue_generated'],
                'net_benefit': net_benefit,
                'cost_effectiveness': 'high' if net_benefit > 0 else 'medium'
            },
            'climate_impacts': {
                'temperature_reduction': temp_reduction,
                'sea_level_reduction': sea_level_reduction
            }
        }
        
        return results
    
    def _simulate_general_climate(
        self,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run a general climate simulation."""
        target_year = params.get('target_year', 2050)
        countries = params.get('countries', ['Global'])
        
        # Combine multiple models for general simulation
        temp_results = self._simulate_temperature_projection(params)
        emission_results = self._simulate_emission_reduction(params)
        
        results = {
            'scenario': 'General climate simulation',
            'countries': countries,
            'temperature': temp_results['temperature'],
            'emissions': emission_results['emissions'],
            'combined_impacts': {
                'overall_risk': 'high' if temp_results['temperature']['increase'] > 2 else 'medium',
                'adaptation_needed': 'significant' if temp_results['temperature']['increase'] > 1.5 else 'moderate',
                'mitigation_priority': 'urgent' if temp_results['temperature']['increase'] > 2.5 else 'important'
            }
        }
        
        return results
    
    def _generate_emission_time_series(
        self,
        current_emissions: float,
        target_emissions: float,
        target_year: int
    ) -> List[Dict[str, Any]]:
        """Generate a time series of emissions reduction."""
        years = list(range(2024, target_year + 1))
        time_series = []
        
        for year in years:
            progress = (year - 2024) / (target_year - 2024)
            # Linear reduction
            emissions = current_emissions - (current_emissions - target_emissions) * progress
            time_series.append({
                'year': year,
                'emissions': round(emissions, 2),
                'reduction': round(current_emissions - emissions, 2)
            })
        
        return time_series
    
    def get_simulation_capabilities(self) -> Dict[str, Any]:
        """Get information about simulation capabilities."""
        return {
            'available_models': list(self.climate_models.keys()),
            'simulation_types': [
                'emission_reduction',
                'renewable_adoption', 
                'temperature_projection',
                'sea_level_rise',
                'policy_impact',
                'general_climate'
            ],
            'parameters': self.parameters,
            'scenarios': ['RCP2.6', 'RCP4.5', 'RCP8.5'],
            'time_horizon': '2024-2100'
        }
