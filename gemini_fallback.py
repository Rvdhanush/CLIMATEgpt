"""
Gemini API Integration as Intelligent Fallback
Provides advanced reasoning when rule-based system needs help
"""

import google.generativeai as genai
import os
import logging
from typing import Dict, List, Any, Optional
import json
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GeminiFallback:
    """
    Gemini AI fallback for complex climate queries and advanced reasoning
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or "AIzaSyBmQtWnSo4-1REd-b5Ql4B1Iy9IE9Mga88"
        self.model = None
        self.initialized = False
        
        # Initialize Gemini
        self._initialize_gemini()
        
        # Climate expert system prompt
        self.system_prompt = """
You are ClimateGPT, an expert climate scientist with access to the latest climate data and research. 

Your expertise includes:
- Climate science and meteorology
- Regional climate patterns and variations
- Climate change impacts and projections
- Renewable energy and sustainability
- Policy analysis and recommendations
- Uncertainty quantification in climate data

Guidelines for responses:
1. Always provide scientifically accurate information
2. Include uncertainty ranges when available
3. Cite authoritative sources (IPCC, NASA, NOAA, Berkeley Earth)
4. Be specific about regional differences
5. Explain complex concepts clearly
6. Include confidence levels for projections
7. Acknowledge limitations in data or knowledge

Response format:
- Use structured markdown with ## and ### headers
- Include Key Insights, Impacts, and Data Reliability sections
- Provide specific numbers with uncertainty ranges
- Always mention data sources and confidence levels
"""
    
    def _initialize_gemini(self):
        """Initialize Gemini API"""
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            self.initialized = True
            logger.info("✅ Gemini API initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Gemini API: {e}")
            self.initialized = False
    
    def is_available(self) -> bool:
        """Check if Gemini fallback is available"""
        return self.initialized and self.model is not None
    
    def should_use_fallback(self, query: str, query_type: str, confidence: float = None) -> bool:
        """
        Determine if we should use Gemini fallback
        
        Use Gemini when:
        1. Query is very complex or nuanced
        2. Asking for explanations or "why" questions
        3. Requesting comparisons across multiple dimensions
        4. Need causal reasoning
        5. Rule-based system has low confidence
        """
        
        # Always use fallback for explanation queries
        explanation_keywords = ['why', 'how does', 'explain', 'what causes', 'reason for', 'because']
        if any(keyword in query.lower() for keyword in explanation_keywords):
            return True
        
        # Use for complex comparison queries
        complex_comparison_keywords = ['compare', 'difference between', 'vs', 'versus', 'contrast']
        comparison_count = sum(1 for keyword in complex_comparison_keywords if keyword in query.lower())
        if comparison_count > 0 and len(query.split()) > 10:  # Complex comparison
            return True
        
        # Use for causal reasoning
        causal_keywords = ['impact of', 'effect of', 'consequence', 'result in', 'lead to']
        if any(keyword in query.lower() for keyword in causal_keywords):
            return True
        
        # Use for policy and recommendation queries
        policy_keywords = ['should', 'recommend', 'policy', 'strategy', 'approach', 'solution']
        if any(keyword in query.lower() for keyword in policy_keywords):
            return True
        
        # Use if rule-based system has low confidence
        if confidence and confidence < 0.7:
            return True
        
        # Use for very long, complex queries
        if len(query.split()) > 20:
            return True
        
        return False
    
    async def generate_fallback_response(self, 
                                       query: str, 
                                       query_type: str, 
                                       entities: Dict[str, List[str]], 
                                       available_data: Dict[str, Any] = None,
                                       context: str = None) -> str:
        """
        Generate response using Gemini for complex queries
        """
        
        if not self.is_available():
            return self._generate_unavailable_response(query, query_type, entities)
        
        try:
            # Build context-aware prompt
            prompt = self._build_context_prompt(query, query_type, entities, available_data, context)
            
            # Generate response with Gemini
            response = self.model.generate_content(prompt)
            
            # Process and format response
            formatted_response = self._format_gemini_response(response.text, query, entities)
            
            logger.info(f"✅ Gemini fallback generated response for: {query[:50]}...")
            return formatted_response
            
        except Exception as e:
            logger.error(f"❌ Gemini fallback failed: {e}")
            return self._generate_error_fallback(query, query_type, entities, str(e))
    
    def _build_context_prompt(self, 
                            query: str, 
                            query_type: str, 
                            entities: Dict[str, List[str]], 
                            available_data: Dict[str, Any] = None,
                            context: str = None) -> str:
        """Build context-aware prompt for Gemini"""
        
        locations = entities.get('locations', [])
        timeframes = entities.get('timeframes', [])
        technologies = entities.get('technologies', [])
        
        prompt = f"{self.system_prompt}\n\n"
        
        # Add query context
        prompt += f"Query Type: {query_type}\n"
        prompt += f"User Question: {query}\n\n"
        
        # Add entity context
        if locations:
            prompt += f"Locations of interest: {', '.join(locations)}\n"
        if timeframes:
            prompt += f"Time frames: {', '.join(timeframes)}\n"
        if technologies:
            prompt += f"Technologies: {', '.join(technologies)}\n"
        
        # Add available data context
        if available_data:
            prompt += "\nAvailable Data Context:\n"
            for data_type, data in available_data.items():
                if data and 'source' in data:
                    prompt += f"- {data_type}: {data.get('source', 'Unknown source')}\n"
                    if 'current_value' in data:
                        prompt += f"  Current value: {data['current_value']}\n"
        
        # Add conversation context if available
        if context:
            prompt += f"\nPrevious context: {context}\n"
        
        # Add specific instructions based on query type
        if query_type == 'forecast':
            prompt += "\nFocus on: Future climate projections with uncertainty ranges\n"
        elif query_type == 'simulation':
            prompt += "\nFocus on: Scenario analysis and what-if outcomes\n"
        elif query_type == 'policy':
            prompt += "\nFocus on: Policy recommendations and implementation strategies\n"
        
        prompt += "\nPlease provide a comprehensive, scientifically accurate response following the structured format."
        
        return prompt
    
    def _format_gemini_response(self, response_text: str, query: str, entities: Dict[str, List[str]]) -> str:
        """Format Gemini response to match ClimateGPT style"""
        
        locations = entities.get('locations', ['Global'])
        primary_location = locations[0] if locations else 'Global'
        
        # Add ClimateGPT header if not present
        if not response_text.startswith('##'):
            response_text = f"## Climate Analysis for {primary_location.title()}\n\n{response_text}"
        
        # Add Gemini attribution
        response_text += f"\n\n### 🤖 Enhanced Analysis\n"
        response_text += f"- **AI Enhancement:** Advanced reasoning provided by Gemini AI\n"
        response_text += f"- **Analysis Type:** Complex query requiring advanced language understanding\n"
        response_text += f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        response_text += f"- **Confidence:** High (AI-assisted analysis)\n"
        
        return response_text
    
    def _generate_unavailable_response(self, query: str, query_type: str, entities: Dict[str, List[str]]) -> str:
        """Generate response when Gemini is unavailable"""
        
        locations = entities.get('locations', ['Global'])
        primary_location = locations[0] if locations else 'Global'
        
        return f"""
## Climate Analysis for {primary_location.title()}
**Query Type:** {query_type.title()} (Advanced Analysis Requested)

### ⚠️ Advanced AI Temporarily Unavailable

Your query appears to require advanced reasoning capabilities, but the AI enhancement system is currently unavailable.

### What This Means
- **Complex Query Detected:** Your question involves advanced climate reasoning
- **Fallback Mode:** Using standard climate analysis methods
- **Recommendation:** Try rephrasing as a simpler, more direct question

### Available Analysis Types
- **Temperature Forecasts:** "How will [location] temperature change by [year]?"
- **Simple Comparisons:** "Compare temperature in [city1] vs [city2]"
- **Direct Data Queries:** "What's the current climate data for [location]?"

### 🔄 Alternative Approach
Try breaking your question into smaller, more specific parts for more detailed analysis.
        """
    
    def _generate_error_fallback(self, query: str, query_type: str, entities: Dict[str, List[str]], error: str) -> str:
        """Generate response when Gemini encounters an error"""
        
        locations = entities.get('locations', ['Global'])
        primary_location = locations[0] if locations else 'Global'
        
        return f"""
## Climate Analysis for {primary_location.title()}
**Query Type:** {query_type.title()} (AI-Enhanced Analysis)

### 🔧 AI Enhancement Error

I encountered an issue while trying to provide advanced analysis for your query.

### Error Details
- **Query:** {query[:100]}{'...' if len(query) > 100 else ''}
- **Error Type:** AI processing error
- **Fallback Available:** Yes, using standard climate analysis

### 🔄 What You Can Do
1. **Try Again:** The issue might be temporary
2. **Simplify Query:** Break complex questions into smaller parts
3. **Use Standard Mode:** Ask direct questions about climate data

### Standard Climate Analysis Available
- Temperature forecasts and trends
- Emissions data and projections
- Renewable energy statistics
- Location-specific climate information
        """

# Test the Gemini fallback system
async def test_gemini_fallback():
    """Test Gemini fallback functionality"""
    
    fallback = GeminiFallback()
    
    test_queries = [
        ("Why is Mumbai warming slower than Delhi?", "general", {"locations": ["Mumbai", "Delhi"]}),
        ("Explain the relationship between solar energy adoption and climate change", "policy", {"technologies": ["solar"]}),
        ("What would happen if India achieved net zero emissions by 2050?", "simulation", {"locations": ["India"], "timeframes": ["2050"]}),
        ("Simple temperature query", "forecast", {"locations": ["Chennai"]})  # Should not use fallback
    ]
    
    for query, query_type, entities in test_queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print(f"Should use fallback: {fallback.should_use_fallback(query, query_type)}")
        
        if fallback.should_use_fallback(query, query_type):
            print("Using Gemini fallback...")
            response = await fallback.generate_fallback_response(query, query_type, entities)
            print(f"Response length: {len(response)} characters")
        else:
            print("Using standard system...")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_gemini_fallback())
