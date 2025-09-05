"""
AI Answer Generator - Combines retrieved data with intelligent AI responses
"""

import google.generativeai as genai
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIAnswerGenerator:
    """
    AI-powered answer generator that combines retrieved data with intelligent responses
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or "AIzaSyBmQtWnSo4-1REd-b5Ql4B1Iy9IE9Mga88"
        self.model = None
        self.initialized = False
        
        self._initialize_gemini()
        
        # Answer generation prompt
        self.answer_prompt = """
You are ClimateGPT's AI Answer Generator. Your job is to create intelligent, comprehensive answers by combining retrieved climate data with AI reasoning.

For each query, you will receive:
1. **Retrieved Data** - Actual climate data from various sources
2. **Query Context** - What the user is asking for
3. **Data Sources** - Where the data came from

Your task:
1. **Analyze the retrieved data** - What does it tell us?
2. **Answer the specific question** - Directly address what was asked
3. **Provide context** - Explain what the data means
4. **Add insights** - What patterns or trends do you see?
5. **Be conversational** - Write like a knowledgeable climate expert

Response format:
- Start with a direct answer to the question
- Use the retrieved data to support your answer
- Explain what the data means in simple terms
- Add relevant insights and context
- Be specific about locations, timeframes, and values
- Use emojis to make it engaging but not excessive

Always ground your answer in the actual data provided, but add intelligent analysis and context.
"""
    
    def _initialize_gemini(self):
        """Initialize Gemini API for answer generation"""
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            self.initialized = True
            logger.info("✅ AI Answer Generator initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize AI Answer Generator: {e}")
            self.initialized = False
    
    def is_available(self) -> bool:
        """Check if AI answer generator is available"""
        return self.initialized and self.model is not None
    
    async def generate_ai_answer(self, query: str, query_type: str, entities: Dict[str, List[str]], 
                                retrieved_data: Dict[str, Any], static_response: str = "") -> str:
        """
        Generate AI-powered answer combining retrieved data with intelligent analysis
        """
        
        if not self.is_available():
            return self._generate_fallback_answer(query, retrieved_data, static_response)
        
        try:
            # Build answer generation prompt
            answer_prompt = self._build_answer_prompt(query, query_type, entities, retrieved_data, static_response)
            
            # Get AI-generated answer
            response = self.model.generate_content(answer_prompt)
            
            logger.info(f"✅ AI answer generated for: {query[:50]}...")
            return response.text
            
        except Exception as e:
            logger.error(f"❌ AI answer generation failed: {e}")
            return self._generate_error_answer(query, retrieved_data, static_response, str(e))
    
    def _build_answer_prompt(self, query: str, query_type: str, entities: Dict[str, List[str]], 
                           retrieved_data: Dict[str, Any], static_response: str) -> str:
        """Build prompt for AI answer generation"""
        
        locations = entities.get('locations', [])
        timeframes = entities.get('timeframes', [])
        technologies = entities.get('technologies', [])
        
        prompt = f"{self.answer_prompt}\n\n"
        prompt += f"**User Query:** {query}\n"
        prompt += f"**Query Type:** {query_type}\n"
        prompt += f"**Entities:** {json.dumps(entities, indent=2)}\n\n"
        
        prompt += "**Retrieved Data:**\n"
        for data_type, data in retrieved_data.items():
            if data and isinstance(data, dict):
                prompt += f"- {data_type.upper()}: {json.dumps(data, indent=2)}\n"
        
        prompt += f"\n**Static Response (if any):**\n{static_response}\n\n"
        prompt += "Please generate an intelligent, comprehensive answer that combines this data with AI analysis."
        
        return prompt
    
    def _generate_fallback_answer(self, query: str, retrieved_data: Dict[str, Any], static_response: str) -> str:
        """Generate fallback answer when AI is unavailable"""
        
        # Extract key data points
        data_summary = self._extract_data_summary(retrieved_data)
        
        if static_response:
            return f"## ClimateGPT Response\n\n{static_response}\n\n---\n\n**Data Sources Used:** {data_summary}"
        else:
            return f"## ClimateGPT Response\n\nBased on the available data: {data_summary}\n\n*Note: AI analysis temporarily unavailable - showing retrieved data only.*"
    
    def _generate_error_answer(self, query: str, retrieved_data: Dict[str, Any], static_response: str, error: str) -> str:
        """Generate answer when AI encounters an error"""
        
        data_summary = self._extract_data_summary(retrieved_data)
        
        return f"## ClimateGPT Response\n\n{static_response}\n\n---\n\n**Data Sources:** {data_summary}\n\n*Note: AI analysis encountered an error - showing basic data interpretation.*"
    
    def _extract_data_summary(self, retrieved_data: Dict[str, Any]) -> str:
        """Extract summary of retrieved data"""
        sources = []
        for data_type, data in retrieved_data.items():
            if data and isinstance(data, dict):
                source = data.get('source', f'{data_type} data')
                sources.append(source)
        return ', '.join(sources) if sources else 'Climate database'
    
    def format_ai_answer(self, query: str, ai_answer: str, data_sources: List[str]) -> str:
        """Format the AI answer for display"""
        
        return f"""
## 🤖 AI-Powered Climate Analysis

**Query:** {query}

---

{ai_answer}

---

### 📊 Data Sources
{', '.join(data_sources) if data_sources else 'Climate Database'}

*This response combines retrieved climate data with AI analysis for comprehensive insights.*
        """.strip()

# Test the AI answer generator
async def test_ai_answer_generator():
    """Test the AI answer generator with sample data"""
    
    generator = AIAnswerGenerator()
    
    # Sample retrieved data
    sample_data = {
        'temperature': {
            'source': 'Berkeley Earth Temperature Data',
            'location': 'Chennai',
            'current_value': 28.5,
            'current_year': 2023,
            'uncertainty': 0.2,
            'confidence': 'Very High'
        },
        'climate_projections': {
            'source': 'IPCC Climate Projections',
            'location': 'Chennai',
            'projected_warming': 1.8,
            'timeframe': '2030-2050',
            'confidence': 'High'
        }
    }
    
    test_query = "What's Chennai temperature?"
    query_type = "general"
    entities = {"locations": ["Chennai"]}
    
    print(f"🔍 Testing AI Answer Generator")
    print(f"Query: {test_query}")
    print("=" * 50)
    
    ai_answer = await generator.generate_ai_answer(
        test_query, query_type, entities, sample_data
    )
    
    formatted_answer = generator.format_ai_answer(
        test_query, ai_answer, ["Berkeley Earth", "IPCC"]
    )
    
    print(formatted_answer)

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_ai_answer_generator())
