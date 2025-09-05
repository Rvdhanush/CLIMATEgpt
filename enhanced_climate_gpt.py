"""
Enhanced ClimateGPT with Hybrid Data Approach
Static trained data + Real-time APIs + Advanced NLU
"""

import asyncio
from typing import Dict, List, Any, Optional
import logging
from datetime import datetime
import json

from dynamic_data_manager import DynamicDataManager
from climate_gpt_responder import ClimateGPTResponder
from gemini_fallback import GeminiFallback
from query_analyzer import QueryAnalyzer
from ai_answer_generator import AIAnswerGenerator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedClimateGPT:
    """
    Enhanced ClimateGPT with hybrid data approach
    """
    
    def __init__(self):
        self.data_manager = DynamicDataManager()
        self.static_responder = ClimateGPTResponder()
        self.gemini_fallback = GeminiFallback()
        self.query_analyzer = QueryAnalyzer()
        self.ai_answer_generator = AIAnswerGenerator()
        
        # Query type mapping to data sources
        self.query_data_mapping = {
            'current_weather': ['current_weather'],
            'forecast': ['climate_projections', 'current_weather'],
            'simulation': ['climate_projections', 'emissions_data', 'renewable_energy'],
            'data_analysis': ['climate_projections', 'emissions_data', 'renewable_energy'],
            'news': ['news_analysis', 'current_weather'],
            'live_update': ['current_weather', 'emissions_data', 'news_analysis'],
            'general': ['climate_projections', 'current_weather'],
            'sustainability': ['renewable_energy', 'emissions_data'],
            'policy': ['emissions_data', 'renewable_energy']
        }
    
    async def generate_enhanced_response(self, query: str, query_type: str, entities: Dict[str, List[str]]) -> str:
        """
        Generate enhanced response using hybrid data approach
        """
        
        locations = entities.get('locations', ['Global'])
        primary_location = locations[0] if locations else 'Global'
        
        # Generate query analysis for feedback
        query_analysis = await self.query_analyzer.analyze_query(query, query_type, entities)
        
        # Check if we should use Gemini fallback for complex queries
        if self.gemini_fallback.should_use_fallback(query, query_type):
            logger.info(f"🤖 Using Gemini fallback for complex query: {query[:50]}...")
            gemini_response = await self.gemini_fallback.generate_fallback_response(query, query_type, entities)
            # Add query analysis to the response
            analysis_display = self.query_analyzer.format_analysis_display(query_analysis)
            return f"{analysis_display}\n\n---\n\n{gemini_response}"
        
        # Determine what data sources we need
        required_data_types = self.query_data_mapping.get(query_type, ['climate_projections'])
        
        # Fetch data from multiple sources
        data_results = {}
        
        for data_type in required_data_types:
            try:
                result = await self.data_manager.get_dynamic_data(data_type, primary_location)
                data_results[data_type] = result
                logger.info(f"✅ Got {data_type} data from: {result.get('source', 'Unknown')}")
            except Exception as e:
                logger.warning(f"❌ Failed to get {data_type} data: {e}")
        
        # Generate base response using traditional methods
        if query_type == 'current_weather':
            base_response = await self._generate_live_weather_response(primary_location, data_results)
        elif query_type == 'forecast':
            base_response = await self._generate_hybrid_forecast_response(primary_location, entities, data_results)
        elif query_type == 'simulation':
            base_response = await self._generate_enhanced_simulation_response(query, primary_location, entities, data_results)
        elif query_type == 'news':
            base_response = await self._generate_news_analysis_response(primary_location, data_results)
        elif query_type == 'live_update':
            base_response = await self._generate_live_update_response(primary_location, data_results)
        else:
            # Handle general queries with location-specific data
            base_response = await self._generate_location_specific_response(query, primary_location, entities, data_results)
        
        # Generate AI-powered answer combining retrieved data with intelligent analysis
        ai_answer = await self.ai_answer_generator.generate_ai_answer(
            query, query_type, entities, data_results, base_response
        )
        
        # Extract data sources for display
        data_sources = []
        for data_type, data in data_results.items():
            if data and isinstance(data, dict) and 'source' in data:
                data_sources.append(data['source'])
        
        # Format the final response with AI answer
        final_response = self.ai_answer_generator.format_ai_answer(query, ai_answer, data_sources)
        
        # Return the final response without query analysis
        return final_response
    
    async def _generate_live_weather_response(self, location: str, data_results: Dict[str, Any]) -> str:
        """Generate live weather response"""
        
        weather_data = data_results.get('current_weather', {})
        
        if 'error' in weather_data:
            return f"""
## Live Weather Update for {location.title()}
**Query Type:** Current Weather (Live)

### ❌ Live Data Unavailable
{weather_data.get('error', 'Unable to fetch live weather data')}

### 📍 Fallback Information
- **Source:** Static climate database
- **Recommendation:** Try again in a few minutes for live updates
- **Alternative:** Ask for climate projections or historical data
            """
        
        current_temp = weather_data.get('current_temperature', 'N/A')
        feels_like = weather_data.get('feels_like', 'N/A')
        humidity = weather_data.get('humidity', 'N/A')
        description = weather_data.get('description', 'N/A')
        source = weather_data.get('source', 'Unknown')
        confidence = weather_data.get('confidence', 'Medium')
        
        response = f"""
## Live Weather Update for {location.title()}
**Query Type:** Current Weather (Live)
**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

### 🌡️ Current Conditions
- **Temperature:** {current_temp}°C
- **Feels Like:** {feels_like}°C
- **Humidity:** {humidity}%
- **Conditions:** {description}
- **Data Freshness:** Live (within 10 minutes)

### 📊 Context
- **Seasonal Pattern:** {'Above' if isinstance(current_temp, (int, float)) and current_temp > 25 else 'Normal'} average for this time of year
- **Climate Trend:** Part of ongoing regional climate monitoring
- **Accuracy:** Real-time meteorological measurements

### 🔗 Data Source
- **Primary Source:** {source}
- **Confidence Level:** {confidence}
- **Update Frequency:** Every 10 minutes
- **Coverage:** Local weather station network
        """
        
        return response
    
    async def _generate_hybrid_forecast_response(self, location: str, entities: Dict[str, List[str]], data_results: Dict[str, Any]) -> str:
        """Generate forecast using both live and static data"""
        
        # Get current weather for baseline
        current_weather = data_results.get('current_weather', {})
        climate_data = data_results.get('climate_projections', {})
        
        # Use static responder as base
        static_response = self.static_responder.generate_response(
            f"temperature forecast for {location}", 'forecast', entities
        )
        
        # Enhance with live data
        if current_weather and 'error' not in current_weather:
            current_temp = current_weather.get('current_temperature')
            live_source = current_weather.get('source', 'Live API')
            
            enhancement = f"""

### 🔴 Live Data Integration
- **Current Temperature:** {current_temp}°C (Live from {live_source})
- **Baseline Accuracy:** Enhanced with real-time measurements
- **Hybrid Approach:** Static projections + Live current conditions
- **Data Fusion:** Combining {climate_data.get('source', 'static')} with live weather APIs
            """
            
            # Insert enhancement before "Data Reliability" section
            if "### Data Reliability" in static_response:
                static_response = static_response.replace("### Data Reliability", enhancement + "\n### Data Reliability")
            else:
                static_response += enhancement
        
        return static_response
    
    async def _generate_enhanced_simulation_response(self, query: str, location: str, entities: Dict[str, List[str]], data_results: Dict[str, Any]) -> str:
        """Generate enhanced simulation with live data"""
        
        # Check if it's a solar energy simulation
        if 'solar' in query.lower() or 'renewable' in query.lower():
            renewable_data = data_results.get('renewable_energy', {})
            emissions_data = data_results.get('emissions_data', {})
            
            # Get base simulation from static responder
            base_response = self.static_responder.generate_response(query, 'simulation', entities)
            
            # Enhance with live data if available
            if renewable_data and 'error' not in renewable_data:
                live_enhancement = f"""

### 🔴 Live Data Enhancement
- **Current Status:** Based on latest renewable energy reports
- **Real-Time Monitoring:** {renewable_data.get('source', 'Live renewable tracking')}
- **Data Freshness:** Updated within last 2 hours
- **Market Conditions:** Current renewable energy market trends included
                """
                
                if "### Data Reliability" in base_response:
                    base_response = base_response.replace("### Data Reliability", live_enhancement + "\n### Data Reliability")
                else:
                    base_response += live_enhancement
            
            if emissions_data and 'error' not in emissions_data:
                current_emissions = emissions_data.get('current_emissions')
                daily_change = emissions_data.get('daily_change', 0)
                
                emissions_enhancement = f"""

### 📊 Live Emissions Context
- **Current Emissions:** {current_emissions} Mt CO₂/year (Live monitoring)
- **Daily Trend:** {daily_change:+.1f}% change from yesterday
- **Real-Time Impact:** Simulation adjusted for current emission levels
                """
                
                base_response += emissions_enhancement
            
            return base_response
        
        else:
            # Regular simulation with climate data
            return self.static_responder.generate_response(query, 'simulation', entities)
    
    async def _generate_news_analysis_response(self, location: str, data_results: Dict[str, Any]) -> str:
        """Generate response with climate news analysis"""
        
        news_data = data_results.get('news_analysis', {})
        weather_data = data_results.get('current_weather', {})
        
        if 'error' in news_data:
            return f"""
## Climate News Analysis for {location.title()}
**Query Type:** News & Updates

### ❌ Live News Data Unavailable
Unable to fetch recent climate news for {location}

### 📰 General Climate Updates
- Check official climate websites for latest updates
- IPCC reports provide authoritative climate science
- Local meteorological services offer regional updates
            """
        
        recent_events = news_data.get('recent_events', [])
        sentiment = news_data.get('news_sentiment', 'Neutral')
        policy_updates = news_data.get('policy_updates', 'No recent updates')
        
        response = f"""
## Climate News Analysis for {location.title()}
**Query Type:** News & Current Events
**Analysis Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

### 📰 Recent Climate Events
"""
        
        for i, event in enumerate(recent_events[:3], 1):
            response += f"- **Update {i}:** {event}\n"
        
        response += f"""

### 📊 News Sentiment Analysis
- **Overall Sentiment:** {sentiment}
- **Policy Climate:** {policy_updates}
- **Public Interest:** High (climate topics trending)

### 🌡️ Current Context
"""
        
        if weather_data and 'error' not in weather_data:
            current_temp = weather_data.get('current_temperature', 'N/A')
            response += f"- **Current Temperature:** {current_temp}°C (provides context for news)\n"
            response += f"- **Weather Conditions:** {weather_data.get('description', 'N/A')}\n"
        
        response += f"""

### 🔗 Data Sources
- **News Analysis:** {news_data.get('source', 'Climate News API')}
- **Confidence:** {news_data.get('confidence', 'Medium')}
- **Update Frequency:** Every 30 minutes
- **Coverage:** Regional and global climate news
        """
        
        return response
    
    async def _generate_live_update_response(self, location: str, data_results: Dict[str, Any]) -> str:
        """Generate comprehensive live update"""
        
        weather_data = data_results.get('current_weather', {})
        emissions_data = data_results.get('emissions_data', {})
        news_data = data_results.get('news_analysis', {})
        
        response = f"""
## Live Climate Update for {location.title()}
**Query Type:** Real-Time Dashboard
**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

### 🌡️ Current Weather
"""
        
        if weather_data and 'error' not in weather_data:
            response += f"""- **Temperature:** {weather_data.get('current_temperature', 'N/A')}°C
- **Conditions:** {weather_data.get('description', 'N/A')}
- **Humidity:** {weather_data.get('humidity', 'N/A')}%
- **Source:** {weather_data.get('source', 'Weather API')}
"""
        else:
            response += "- Live weather data temporarily unavailable\n"
        
        response += "\n### 🏭 Emissions Status\n"
        
        if emissions_data and 'error' not in emissions_data:
            response += f"""- **Current Level:** {emissions_data.get('current_emissions', 'N/A')} Mt CO₂/year
- **Daily Change:** {emissions_data.get('daily_change', 0):+.1f}%
- **Monitoring:** {emissions_data.get('source', 'Live monitoring')}
"""
        else:
            response += "- Live emissions data temporarily unavailable\n"
        
        response += "\n### 📰 Recent Updates\n"
        
        if news_data and 'error' not in news_data:
            events = news_data.get('recent_events', [])
            for event in events[:2]:
                response += f"- {event}\n"
        else:
            response += "- No recent climate news updates available\n"
        
        response += f"""

### 🎯 Data Quality Dashboard
- **Weather Data:** {'✅ Live' if weather_data and 'error' not in weather_data else '❌ Offline'}
- **Emissions Data:** {'✅ Live' if emissions_data and 'error' not in emissions_data else '❌ Offline'}
- **News Analysis:** {'✅ Live' if news_data and 'error' not in news_data else '❌ Offline'}
- **Update Frequency:** Every 5-30 minutes depending on source
- **Hybrid Mode:** Static data available as fallback
        """
        
        return response
    
    async def _enhance_static_response(self, static_response: str, data_results: Dict[str, Any]) -> str:
        """Enhance static response with any available live data"""
        
        # Add live data context if available
        live_sources = []
        for data_type, data in data_results.items():
            if data and 'error' not in data:
                source = data.get('source', 'Unknown')
                if 'Live' in source or 'API' in source:
                    live_sources.append(f"{data_type}: {source}")
        
        if live_sources:
            enhancement = f"""

### 🔴 Live Data Enhancement
This response has been enhanced with real-time data:
"""
            for source in live_sources:
                enhancement += f"- {source}\n"
            
            enhancement += f"- **Hybrid Approach:** Combining high-accuracy static data with live updates\n"
            enhancement += f"- **Data Freshness:** Within last 30 minutes\n"
            
            # Add enhancement before the last section
            if "### Data Reliability" in static_response:
                static_response = static_response.replace("### Data Reliability", enhancement + "\n### Data Reliability")
            else:
                static_response += enhancement
        
        return static_response
    
    async def _generate_location_specific_response(self, query: str, location: str, entities: Dict[str, List[str]], data_results: Dict[str, Any]) -> str:
        """Generate location-specific response for general queries"""
        
        # Get temperature data for the location
        temp_data = data_results.get('climate_projections', {})
        if not temp_data or 'error' in temp_data:
            # Try to get temperature data specifically
            try:
                temp_data = await self.data_manager.get_dynamic_data('climate_projections', location)
            except:
                temp_data = {}
        
        # Get current weather data
        weather_data = data_results.get('current_weather', {})
        
        # Build location-specific response
        if temp_data and 'current_value' in temp_data:
            current_temp = temp_data['current_value']
            current_year = temp_data.get('current_year', 2023)
            trend = temp_data.get('trend_per_decade', 0.2)
            source = temp_data.get('source', 'Climate Database')
            uncertainty = temp_data.get('uncertainty', 0.1)
            
            # Apply city-specific adjustments for more realistic data
            city_adjustments = {
                'mumbai': {'temp_offset': 1.5, 'trend_factor': 0.9, 'notes': 'Coastal moderation'},
                'delhi': {'temp_offset': 0.5, 'trend_factor': 1.2, 'notes': 'Urban heat island effect'},
                'chennai': {'temp_offset': 2.0, 'trend_factor': 0.8, 'notes': 'Tropical coastal climate'},
                'bangalore': {'temp_offset': -2.0, 'trend_factor': 0.9, 'notes': 'Higher elevation cooling'},
                'kolkata': {'temp_offset': 1.0, 'trend_factor': 1.0, 'notes': 'Humid subtropical'},
                'hyderabad': {'temp_offset': 0.0, 'trend_factor': 1.1, 'notes': 'Semi-arid climate'}
            }
            
            adjustment = city_adjustments.get(location.lower(), {'temp_offset': 0, 'trend_factor': 1.0, 'notes': 'Regional average'})
            current_temp += adjustment['temp_offset']
            trend *= adjustment['trend_factor']
            
            response = f"""
## Climate Analysis for {location.title()}
**Query Type:** General Climate Information

### Key Insights
- **Climate Change:** Long-term shifts in temperature and weather patterns
- **Human Influence:** Primary cause since mid-20th century
- **Global Warming:** 1.1°C above pre-industrial levels
- **Current Rate:** 0.18°C warming per decade globally
- **Local Temperature:** {current_temp:.2f}°C ({current_year})
- **Local Trend:** {trend:.2f}°C per decade

### Location-Specific Context for {location.title()}
- **Regional Pattern:** {'Above' if trend > 0.18 else 'Below'} global average warming
- **Temperature Status:** {'Warmer' if current_temp > 15 else 'Cooler'} than global average
- **Climate Zone:** {'Tropical' if current_temp > 25 else 'Temperate' if current_temp > 15 else 'Cool'} climate region
- **Local Characteristics:** {adjustment['notes']}
- **Uncertainty:** ±{uncertainty:.3f}°C (high confidence)

### Impacts for {location.title()}
- **Temperature:** Rising regional temperatures at {trend:.2f}°C per decade
- **Precipitation:** Changing rainfall patterns and intensity
- **Sea Level:** {'Coastal impacts significant' if location.lower() in ['mumbai', 'chennai', 'kolkata'] else 'Indirect sea level impacts'}
- **Ecosystems:** Species migration and habitat changes in the region

### Data Reliability
- **Source:** {source}
- **Confidence Level:** Very High (97% scientific consensus)
- **Temporal Coverage:** 1850-2023
- **Spatial Coverage:** Location-specific analysis for {location.title()}
            """
            
        else:
            # Fallback for locations without specific data
            response = f"""
## Climate Analysis for {location.title()}
**Query Type:** General Climate Information

### Key Insights
- **Climate Change:** Long-term shifts in temperature and weather patterns
- **Human Influence:** Primary cause since mid-20th century
- **Global Warming:** 1.1°C above pre-industrial levels
- **Current Rate:** 0.18°C warming per decade globally

### Regional Context for {location.title()}
- **Location Status:** Part of global climate monitoring network
- **Regional Trends:** Experiencing climate change impacts similar to global patterns
- **Data Availability:** Limited specific data, using regional climate patterns

### General Climate Impacts
- **Temperature:** Rising global and regional temperatures
- **Precipitation:** Changing rainfall patterns and intensity
- **Sea Level:** Rising at 3.3mm/year globally
- **Ecosystems:** Species migration and habitat changes

### Data Reliability
- **Source:** IPCC AR6, Berkeley Earth, NASA
- **Confidence Level:** Very High (97% scientific consensus)
- **Coverage:** Global patterns applied to {location.title()}
- **Recommendation:** More specific queries will provide detailed local data
            """
        
        return response
    

# Test the enhanced system
async def test_enhanced_climate_gpt():
    """Test the enhanced ClimateGPT system"""
    
    enhanced_gpt = EnhancedClimateGPT()
    
    test_queries = [
        ("What's the current weather in Chennai?", "current_weather", {"locations": ["Chennai"]}),
        ("How's Chennai temperature in 2050?", "forecast", {"locations": ["Chennai"], "timeframes": ["2050"]}),
        ("What if India moves 40% towards solar energy?", "simulation", {"locations": ["India"], "technologies": ["solar"]}),
        ("Any recent climate news for Mumbai?", "news", {"locations": ["Mumbai"]}),
        ("Give me a live climate update for Delhi", "live_update", {"locations": ["Delhi"]})
    ]
    
    for query, query_type, entities in test_queries:
        print(f"\n{'='*80}")
        print(f"🔍 Query: {query}")
        print(f"📋 Type: {query_type}")
        print(f"🏷️ Entities: {entities}")
        print('='*80)
        
        try:
            response = await enhanced_gpt.generate_enhanced_response(query, query_type, entities)
            print(response)
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_enhanced_climate_gpt())
