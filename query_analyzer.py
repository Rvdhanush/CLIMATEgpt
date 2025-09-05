"""
AI Query Analyzer - Provides feedback and suggestions for user queries
"""

import google.generativeai as genai
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QueryAnalyzer:
    """
    AI-powered query analyzer that provides feedback and suggestions
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or "AIzaSyBmQtWnSo4-1REd-b5Ql4B1Iy9IE9Mga88"
        self.model = None
        self.initialized = False
        
        self._initialize_gemini()
        
        # Query analysis prompt
        self.analysis_prompt = """
You are ClimateGPT's Query Analysis Assistant. Your job is to analyze user queries about climate, weather, and environmental topics and provide helpful feedback.

For each query, provide:
1. **Query Quality Assessment** (1-10 scale)
2. **Clarity Analysis** - Is the query clear and specific?
3. **Scope Analysis** - Is the scope appropriate (not too broad/narrow)?
4. **Suggestions** - How to improve the query for better results
5. **Related Queries** - 2-3 related questions they might also ask
6. **Data Availability** - What data sources would be most relevant

Be encouraging and helpful, not critical. Focus on helping users get better climate insights.

Response format:
- Keep it concise (2-3 sentences per section)
- Use emojis to make it friendly
- Be specific about climate data aspects
- Suggest concrete improvements
"""
    
    def _initialize_gemini(self):
        """Initialize Gemini API for query analysis"""
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            self.initialized = True
            logger.info("✅ Query Analyzer initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Query Analyzer: {e}")
            self.initialized = False
    
    def is_available(self) -> bool:
        """Check if query analyzer is available"""
        return self.initialized and self.model is not None
    
    async def analyze_query(self, query: str, query_type: str, entities: Dict[str, List[str]]) -> Dict[str, Any]:
        """
        Analyze a user query and provide feedback and suggestions
        """
        
        if not self.is_available():
            return self._generate_fallback_analysis(query, query_type, entities)
        
        try:
            # Build analysis prompt
            analysis_prompt = self._build_analysis_prompt(query, query_type, entities)
            
            # Get AI analysis
            response = self.model.generate_content(analysis_prompt)
            
            # Parse and structure the analysis
            analysis = self._parse_analysis_response(response.text, query, query_type, entities)
            
            logger.info(f"✅ Query analysis completed for: {query[:50]}...")
            return analysis
            
        except Exception as e:
            logger.error(f"❌ Query analysis failed: {e}")
            return self._generate_error_analysis(query, query_type, entities, str(e))
    
    def _build_analysis_prompt(self, query: str, query_type: str, entities: Dict[str, List[str]]) -> str:
        """Build prompt for query analysis"""
        
        locations = entities.get('locations', [])
        timeframes = entities.get('timeframes', [])
        technologies = entities.get('technologies', [])
        
        prompt = f"{self.analysis_prompt}\n\n"
        prompt += f"User Query: '{query}'\n"
        prompt += f"Detected Query Type: {query_type}\n"
        prompt += f"Extracted Entities: {json.dumps(entities, indent=2)}\n\n"
        prompt += "Please analyze this query and provide helpful feedback and suggestions."
        
        return prompt
    
    def _parse_analysis_response(self, response_text: str, query: str, query_type: str, entities: Dict[str, List[str]]) -> Dict[str, Any]:
        """Parse and structure the AI analysis response"""
        
        # Extract key information from response
        analysis = {
            'query': query,
            'query_type': query_type,
            'entities': entities,
            'timestamp': datetime.now().isoformat(),
            'raw_analysis': response_text,
            'quality_score': self._extract_quality_score(response_text),
            'suggestions': self._extract_suggestions(response_text),
            'related_queries': self._extract_related_queries(response_text),
            'data_sources': self._extract_data_sources(response_text),
            'clarity_feedback': self._extract_clarity_feedback(response_text)
        }
        
        return analysis
    
    def _extract_quality_score(self, text: str) -> int:
        """Extract quality score from analysis text"""
        import re
        score_match = re.search(r'(\d+)/10|score[:\s]*(\d+)', text.lower())
        if score_match:
            return int(score_match.group(1) or score_match.group(2))
        return 7  # Default score
    
    def _extract_suggestions(self, text: str) -> List[str]:
        """Extract improvement suggestions"""
        suggestions = []
        lines = text.split('\n')
        in_suggestions = False
        
        for line in lines:
            line = line.strip()
            if 'suggestion' in line.lower() or 'improve' in line.lower():
                in_suggestions = True
            elif in_suggestions and line.startswith('-') or line.startswith('•'):
                suggestions.append(line[1:].strip())
            elif in_suggestions and line and not line.startswith(' '):
                break
        
        return suggestions[:3] if suggestions else ["Try being more specific about location or timeframe"]
    
    def _extract_related_queries(self, text: str) -> List[str]:
        """Extract related query suggestions"""
        related = []
        lines = text.split('\n')
        in_related = False
        
        for line in lines:
            line = line.strip()
            if 'related' in line.lower() or 'also ask' in line.lower():
                in_related = True
            elif in_related and (line.startswith('-') or line.startswith('•') or line.startswith('1.') or line.startswith('2.')):
                clean_line = re.sub(r'^[\d\-\•\.\s]+', '', line).strip()
                if clean_line:
                    related.append(clean_line)
            elif in_related and line and not line.startswith(' '):
                break
        
        return related[:3] if related else [
            "What's the current temperature trend?",
            "How will this location be affected by climate change?",
            "What are the main climate risks here?"
        ]
    
    def _extract_data_sources(self, text: str) -> List[str]:
        """Extract relevant data sources"""
        sources = []
        if 'temperature' in text.lower():
            sources.append('Temperature Data')
        if 'emission' in text.lower():
            sources.append('Emissions Data')
        if 'renewable' in text.lower() or 'solar' in text.lower():
            sources.append('Renewable Energy Data')
        if 'forecast' in text.lower() or 'future' in text.lower():
            sources.append('Climate Projections')
        return sources if sources else ['Climate Database']
    
    def _extract_clarity_feedback(self, text: str) -> str:
        """Extract clarity feedback"""
        lines = text.split('\n')
        for line in lines:
            if 'clear' in line.lower() or 'specific' in line.lower():
                return line.strip()
        return "Query is clear and well-formed"
    
    def _generate_fallback_analysis(self, query: str, query_type: str, entities: Dict[str, List[str]]) -> Dict[str, Any]:
        """Generate fallback analysis when AI is unavailable"""
        
        return {
            'query': query,
            'query_type': query_type,
            'entities': entities,
            'timestamp': datetime.now().isoformat(),
            'quality_score': 7,
            'suggestions': [
                "Try being more specific about location or timeframe",
                "Consider asking about specific climate metrics"
            ],
            'related_queries': [
                "What's the current climate data for this location?",
                "How will climate change affect this region?",
                "What are the main environmental concerns here?"
            ],
            'data_sources': ['Climate Database', 'Temperature Data'],
            'clarity_feedback': "Query appears clear and well-formed",
            'raw_analysis': "AI analysis temporarily unavailable - using standard feedback"
        }
    
    def _generate_error_analysis(self, query: str, query_type: str, entities: Dict[str, List[str]], error: str) -> Dict[str, Any]:
        """Generate analysis when AI encounters an error"""
        
        return {
            'query': query,
            'query_type': query_type,
            'entities': entities,
            'timestamp': datetime.now().isoformat(),
            'quality_score': 6,
            'suggestions': [
                "Try rephrasing your question more clearly",
                "Be specific about what climate data you need"
            ],
            'related_queries': [
                "What climate information is available?",
                "How can I get better climate insights?"
            ],
            'data_sources': ['Climate Database'],
            'clarity_feedback': "Query analysis encountered an error",
            'raw_analysis': f"Analysis error: {error}",
            'error': error
        }
    
    def format_analysis_display(self, analysis: Dict[str, Any]) -> str:
        """Format analysis for display in the UI"""
        
        quality_emoji = "🟢" if analysis['quality_score'] >= 8 else "🟡" if analysis['quality_score'] >= 6 else "🔴"
        
        display = f"""
### 🤖 AI Query Analysis

**{quality_emoji} Query Quality:** {analysis['quality_score']}/10
**📝 Clarity:** {analysis['clarity_feedback']}

#### 💡 Suggestions for Better Results
"""
        
        for i, suggestion in enumerate(analysis['suggestions'], 1):
            display += f"{i}. {suggestion}\n"
        
        display += f"""
#### 🔗 Related Queries You Might Ask
"""
        
        for i, related in enumerate(analysis['related_queries'], 1):
            display += f"{i}. \"{related}\"\n"
        
        display += f"""
#### 📊 Relevant Data Sources
- {', '.join(analysis['data_sources'])}

#### 🎯 Analysis Summary
Your query is well-structured and should provide good climate insights. The system will use the best available data sources to give you comprehensive information.
        """
        
        return display

# Test the query analyzer
async def test_query_analyzer():
    """Test the query analyzer with sample queries"""
    
    analyzer = QueryAnalyzer()
    
    test_queries = [
        ("What's Chennai temperature?", "general", {"locations": ["Chennai"]}),
        ("Why is Mumbai warming slower than Delhi?", "general", {"locations": ["Mumbai", "Delhi"]}),
        ("What if India moves 50% to solar energy?", "simulation", {"locations": ["India"], "technologies": ["solar"]}),
        ("Climate data", "general", {})  # Vague query
    ]
    
    for query, query_type, entities in test_queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print('='*60)
        
        analysis = await analyzer.analyze_query(query, query_type, entities)
        display = analyzer.format_analysis_display(analysis)
        print(display)

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_query_analyzer())
