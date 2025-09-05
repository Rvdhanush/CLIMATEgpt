import json
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AnswerComposer:
    """
    Answer Composer Agent responsible for combining data, simulations, and model outputs
    into coherent, well-structured responses for users.
    """
    
    def __init__(self, climate_model):
        self.climate_model = climate_model
        self.response_templates = {
            'forecast': self._compose_forecast_response,
            'simulation': self._compose_simulation_response,
            'policy': self._compose_policy_response,
            'data_analysis': self._compose_data_analysis_response,
            'sustainability': self._compose_sustainability_response,
            'general': self._compose_general_response
        }
    
    def compose_response(
        self,
        query: str,
        relevant_docs: List[Dict[str, Any]],
        query_type: str = 'general',
        temperature: float = 0.7,
        max_tokens: int = 500
    ) -> str:
        """
        Compose a comprehensive response using the climate model and retrieved data.
        
        Args:
            query: The user's question
            relevant_docs: Retrieved relevant documents
            query_type: Type of query for specialized response
            temperature: Model temperature for generation
            max_tokens: Maximum tokens to generate
            
        Returns:
            Composed response string
        """
        try:
            # Prepare context from retrieved documents
            context = self._prepare_context(relevant_docs)
            
            # Create prompt for the climate model
            prompt = self._create_prompt(query, context, query_type)
            
            # Generate response using the climate model
            response = self.climate_model.generate_response(
                prompt=prompt,
                temperature=temperature,
                max_new_tokens=max_tokens
            )
            
            # Post-process and enhance the response
            enhanced_response = self._enhance_response(
                response, query, relevant_docs, query_type
            )
            
            return enhanced_response
            
        except Exception as e:
            logger.error(f"Error composing response: {str(e)}")
            return f"I apologize, but I encountered an error while processing your question: {str(e)}"
    
    def compose_simulation_response(
        self,
        query: str,
        simulation_result: Dict[str, Any],
        relevant_docs: List[Dict[str, Any]]
    ) -> str:
        """
        Compose a specialized response for simulation results.
        
        Args:
            query: The user's simulation query
            simulation_result: Results from the simulation agent
            relevant_docs: Retrieved relevant documents
            
        Returns:
            Formatted simulation response
        """
        try:
            if 'error' in simulation_result:
                return f"I encountered an error while running the simulation: {simulation_result['error']}"
            
            # Extract key information from simulation
            sim_type = simulation_result.get('simulation_type', 'unknown')
            scenario = simulation_result.get('scenario', 'Unknown scenario')
            
            # Create structured response
            response_parts = []
            
            # Header
            response_parts.append(f"## 🔮 Simulation Results: {scenario}")
            
            # Main findings
            if sim_type == 'emission_reduction':
                response_parts.append(self._format_emission_reduction_results(simulation_result))
            elif sim_type == 'renewable_adoption':
                response_parts.append(self._format_renewable_adoption_results(simulation_result))
            elif sim_type == 'temperature_projection':
                response_parts.append(self._format_temperature_projection_results(simulation_result))
            elif sim_type == 'sea_level_rise':
                response_parts.append(self._format_sea_level_rise_results(simulation_result))
            elif sim_type == 'policy_impact':
                response_parts.append(self._format_policy_impact_results(simulation_result))
            else:
                response_parts.append(self._format_general_simulation_results(simulation_result))
            
            # Add context from retrieved documents
            if relevant_docs:
                response_parts.append("\n## 📚 Supporting Evidence")
                for i, doc in enumerate(relevant_docs[:3], 1):
                    source = doc.get('metadata', {}).get('source', 'Unknown')
                    similarity = doc.get('similarity', 0)
                    response_parts.append(f"{i}. **{source}** (relevance: {similarity:.2f})")
                    response_parts.append(f"   {doc['text'][:200]}...")
            
            # Add confidence and limitations
            response_parts.append("\n## ⚠️ Important Notes")
            response_parts.append("- These are simplified simulations for demonstration purposes")
            response_parts.append("- Real climate modeling requires more complex calculations")
            response_parts.append("- Results should be interpreted with appropriate caution")
            
            return "\n".join(response_parts)
            
        except Exception as e:
            logger.error(f"Error composing simulation response: {str(e)}")
            return f"I encountered an error while formatting the simulation results: {str(e)}"
    
    def _prepare_context(self, relevant_docs: List[Dict[str, Any]]) -> str:
        """Prepare context from retrieved documents."""
        if not relevant_docs:
            return "No specific context available."
        
        context_parts = []
        for i, doc in enumerate(relevant_docs[:5], 1):  # Limit to top 5 docs
            source = doc.get('metadata', {}).get('source', 'Unknown')
            text = doc['text']
            similarity = doc.get('similarity', 0)
            
            context_parts.append(f"Source {i} ({source}, relevance: {similarity:.2f}): {text}")
        
        return "\n\n".join(context_parts)
    
    def _create_prompt(
        self,
        query: str,
        context: str,
        query_type: str
    ) -> str:
        """Create a prompt for the climate model."""
        
        base_prompt = f"""You are ClimateGPT, an AI assistant specialized in climate change and sustainability. 
        You have access to the latest climate science and policy information.
        
        User Question: {query}
        
        Relevant Context:
        {context}
        
        Please provide a comprehensive, accurate, and well-sourced answer. Include:
        1. A clear, direct answer to the question
        2. Supporting evidence and data
        3. Relevant statistics and projections
        4. Policy implications where applicable
        5. Sources and confidence levels
        
        Answer:"""
        
        # Add specialized instructions based on query type
        if query_type == 'forecast':
            base_prompt += "\n\nFocus on future projections, scenarios, and climate modeling results."
        elif query_type == 'policy':
            base_prompt += "\n\nFocus on policy analysis, effectiveness, and recommendations."
        elif query_type == 'simulation':
            base_prompt += "\n\nFocus on what-if scenarios and their implications."
        elif query_type == 'sustainability':
            base_prompt += "\n\nFocus on renewable energy, sustainable practices, and environmental solutions."
        
        return base_prompt
    
    def _enhance_response(
        self,
        response: str,
        query: str,
        relevant_docs: List[Dict[str, Any]],
        query_type: str
    ) -> str:
        """Enhance the model response with additional formatting and information."""
        
        # Add confidence score based on document relevance
        avg_similarity = sum(doc.get('similarity', 0) for doc in relevant_docs) / len(relevant_docs) if relevant_docs else 0
        confidence = min(0.95, max(0.3, avg_similarity))
        
        # Add sources
        sources = []
        for doc in relevant_docs[:3]:
            source = doc.get('metadata', {}).get('source', 'Unknown')
            if source not in sources:
                sources.append(source)
        
        # Format the enhanced response
        enhanced_parts = [response]
        
        if sources:
            enhanced_parts.append(f"\n**Sources:** {', '.join(sources)}")
        
        enhanced_parts.append(f"**Confidence:** {confidence:.1%}")
        
        return "\n".join(enhanced_parts)
    
    def _format_emission_reduction_results(self, result: Dict[str, Any]) -> str:
        """Format emission reduction simulation results."""
        emissions = result.get('emissions', {})
        impacts = result.get('climate_impacts', {})
        
        return f"""
**📊 Emission Reduction Analysis:**
- Current emissions: {emissions.get('current', 0):,.0f} Mt CO₂/year
- Reduced emissions: {emissions.get('reduced', 0):,.0f} Mt CO₂/year
- Total reduction: {emissions.get('reduction', 0):,.0f} Mt CO₂/year

**🌡️ Climate Impacts:**
- Temperature reduction: {impacts.get('temperature_reduction', 0):.3f}°C
- Sea level reduction: {impacts.get('sea_level_reduction', 0):.1f} mm
- Confidence level: {impacts.get('confidence', 'medium')}
"""
    
    def _format_renewable_adoption_results(self, result: Dict[str, Any]) -> str:
        """Format renewable energy adoption simulation results."""
        renewable = result.get('renewable_energy', {})
        emissions = result.get('emissions_impact', {})
        
        return f"""
**⚡ Renewable Energy Transition:**
- Current renewable share: {renewable.get('current_share', 0)*100:.1f}%
- Target renewable share: {renewable.get('target_share', 0)*100:.1f}%
- Fossil fuel reduction: {emissions.get('fossil_reduction', 0)*100:.1f}%
- Annual emission reduction: {emissions.get('emission_reduction', 0):,.0f} Mt CO₂

**💰 Economic Analysis:**
- Cost reduction rate: {result.get('cost_analysis', {}).get('levelized_cost_reduction', 0)*100:.1f}% per year
- Grid integration cost: {result.get('cost_analysis', {}).get('grid_integration_cost', 0)*100:.1f}% additional
- Net cost benefit: {result.get('cost_analysis', {}).get('net_cost_benefit', 'unknown')}
"""
    
    def _format_temperature_projection_results(self, result: Dict[str, Any]) -> str:
        """Format temperature projection simulation results."""
        temp = result.get('temperature', {})
        impacts = result.get('impacts', {})
        
        return f"""
**🌡️ Temperature Projections:**
- Current temperature: {temp.get('current', 0):.1f}°C
- Projected temperature: {temp.get('projected', 0):.1f}°C
- Temperature increase: {temp.get('increase', 0):.2f}°C
- Confidence: {result.get('confidence', 'medium')}

**🌍 Climate Impacts:**
- Heat waves: {impacts.get('heat_waves', 'unknown')}
- Precipitation: {impacts.get('precipitation', 'unknown')}
- Sea level: {impacts.get('sea_level', 'unknown')}
- Ecosystems: {impacts.get('ecosystems', 'unknown')}
"""
    
    def _format_sea_level_rise_results(self, result: Dict[str, Any]) -> str:
        """Format sea level rise simulation results."""
        sea_level = result.get('sea_level', {})
        impacts = result.get('impacts', {})
        
        return f"""
**🌊 Sea Level Rise Projections:**
- Current level: {sea_level.get('current', 0):.1f} mm
- Projected rise: {sea_level.get('projected', 0):.1f} mm
- Rise rate: {sea_level.get('rise_rate', 0):.1f} mm/year
- Confidence: {result.get('confidence', 'medium')}

**🏘️ Socioeconomic Impacts:**
- Coastal flooding: {impacts.get('coastal_flooding', 'unknown')}
- Infrastructure damage: {impacts.get('infrastructure_damage', 'unknown')}
- Ecosystem loss: {impacts.get('ecosystem_loss', 'unknown')}
- Population displacement: {impacts.get('displacement', 'unknown')}
"""
    
    def _format_policy_impact_results(self, result: Dict[str, Any]) -> str:
        """Format policy impact simulation results."""
        policy = result.get('policy', {})
        emissions = result.get('emissions', {})
        economic = result.get('economic', {})
        climate = result.get('climate_impacts', {})
        
        return f"""
**📋 Policy Analysis:**
- Policy type: {policy.get('type', 'unknown').replace('_', ' ').title()}
- Implementation time: {policy.get('implementation_time', 0)} years
- Cost per unit: ${policy.get('cost_per_unit', 0):.2f}

**📊 Emission Reductions:**
- Current emissions: {emissions.get('current', 0):,.0f} Mt CO₂/year
- Reduced emissions: {emissions.get('reduced', 0):,.0f} Mt CO₂/year
- Reduction: {emissions.get('reduction_percentage', 0):.1f}%

**💰 Economic Impact:**
- Total cost: ${economic.get('total_cost', 0):,.0f} billion
- Revenue generated: ${economic.get('revenue', 0):,.0f} billion
- Net benefit: ${economic.get('net_benefit', 0):,.0f} billion
- Cost effectiveness: {economic.get('cost_effectiveness', 'unknown')}

**🌍 Climate Benefits:**
- Temperature reduction: {climate.get('temperature_reduction', 0):.3f}°C
- Sea level reduction: {climate.get('sea_level_reduction', 0):.1f} mm
"""
    
    def _format_general_simulation_results(self, result: Dict[str, Any]) -> str:
        """Format general simulation results."""
        temp = result.get('temperature', {})
        emissions = result.get('emissions', {})
        impacts = result.get('combined_impacts', {})
        
        return f"""
**🌡️ Temperature Projections:**
- Current: {temp.get('current', 0):.1f}°C
- Projected: {temp.get('projected', 0):.1f}°C
- Increase: {temp.get('increase', 0):.2f}°C

**📊 Emission Analysis:**
- Current: {emissions.get('current', 0):,.0f} Mt CO₂/year
- Reduced: {emissions.get('reduced', 0):,.0f} Mt CO₂/year
- Reduction: {emissions.get('reduction', 0):,.0f} Mt CO₂/year

**⚠️ Risk Assessment:**
- Overall risk: {impacts.get('overall_risk', 'unknown')}
- Adaptation needed: {impacts.get('adaptation_needed', 'unknown')}
- Mitigation priority: {impacts.get('mitigation_priority', 'unknown')}
"""
    
    def _compose_forecast_response(self, query: str, context: str) -> str:
        """Compose response for forecast queries."""
        return f"Based on current climate models and projections, here's what the data shows about future climate conditions..."
    
    def _compose_simulation_response(self, query: str, context: str) -> str:
        """Compose response for simulation queries."""
        return f"Let me run a simulation to explore the what-if scenario you've described..."
    
    def _compose_policy_response(self, query: str, context: str) -> str:
        """Compose response for policy queries."""
        return f"Here's an analysis of climate policies and their effectiveness based on current research..."
    
    def _compose_data_analysis_response(self, query: str, context: str) -> str:
        """Compose response for data analysis queries."""
        return f"Let me analyze the available climate data to answer your question..."
    
    def _compose_sustainability_response(self, query: str, context: str) -> str:
        """Compose response for sustainability queries."""
        return f"Here's information about sustainable practices and renewable energy solutions..."
    
    def _compose_general_response(self, query: str, context: str) -> str:
        """Compose response for general climate queries."""
        return f"Based on the latest climate science, here's what I can tell you about your question..."
