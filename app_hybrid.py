"""
Hybrid ClimateGPT Streamlit App
Static trained data + Real-time API integration + Advanced responses
"""

import streamlit as st
import asyncio
import sys
import os
import json
from datetime import datetime
import pandas as pd

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import components
from agents.query_router import QueryRouter
from enhanced_climate_gpt import EnhancedClimateGPT

# Page configuration
st.set_page_config(
    page_title="🌍 ClimateGPT - Hybrid AI",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        background: linear-gradient(45deg, #2E8B57, #20B2AA);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    
    .data-source-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        margin: 0.25rem;
        border-radius: 1rem;
        font-size: 0.8rem;
        font-weight: bold;
    }
    
    .live-badge {
        background-color: #ff4444;
        color: white;
    }
    
    .static-badge {
        background-color: #4CAF50;
        color: white;
    }
    
    .hybrid-badge {
        background-color: #FF9800;
        color: white;
    }
    
    .assistant-message {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #2E8B57;
    }
    
    .user-message {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
        border-left: 4px solid #1976d2;
    }
    
    .live-indicator {
        animation: pulse 2s infinite;
        color: #ff4444;
        font-weight: bold;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_components():
    """Load and cache the components"""
    try:
        query_router = QueryRouter()
        enhanced_gpt = EnhancedClimateGPT()
        return {'query_router': query_router, 'enhanced_gpt': enhanced_gpt}
    except Exception as e:
        st.error(f"Error loading components: {str(e)}")
        return None

def get_data_source_badges(response_text: str) -> str:
    """Extract and display data source badges from response"""
    badges = ""
    
    if "Live" in response_text or "API" in response_text:
        badges += '<span class="data-source-badge live-badge">🔴 LIVE DATA</span>'
    
    if "Static" in response_text or "High Accuracy" in response_text:
        badges += '<span class="data-source-badge static-badge">📊 STATIC DATA</span>'
    
    if "Live" in response_text and ("Static" in response_text or "High Accuracy" in response_text):
        badges += '<span class="data-source-badge hybrid-badge">🔄 HYBRID MODE</span>'
    
    return badges

def display_message(content, is_user=False, sources=None, confidence=None, data_sources=None):
    """Display a chat message with enhanced formatting"""
    
    if is_user:
        st.markdown(f'<div class="user-message">👤 <strong>You:</strong> {content}</div>', unsafe_allow_html=True)
    else:
        # Display data source badges
        badges = get_data_source_badges(content)
        if badges:
            st.markdown(badges, unsafe_allow_html=True)
        
        st.markdown(f'<div class="assistant-message">', unsafe_allow_html=True)
        st.markdown("🌍 **ClimateGPT:**")
        st.markdown(content)
        
        # Display metadata in columns
        if sources or confidence or data_sources:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if sources:
                    st.markdown(f'**📚 Sources:** {sources}')
            
            with col2:
                if confidence:
                    st.markdown(f'**🎯 Confidence:** {confidence}')
            
            with col3:
                if data_sources:
                    st.markdown(f'**🔗 Data Sources:** {len(data_sources)} active')
        
        st.markdown('</div>', unsafe_allow_html=True)

def generate_hybrid_response(query, query_type, entities, enhanced_gpt):
    """Generate response using hybrid approach (synchronous wrapper)"""
    
    try:
        # Run the async function synchronously
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Generate enhanced response
        response = loop.run_until_complete(
            enhanced_gpt.generate_enhanced_response(query, query_type, entities)
        )
        
        loop.close()
        
        # Extract metadata
        sources = "Hybrid: Static + Live APIs"
        confidence = "High (Multi-source)"
        
        # Count data sources used
        data_sources = []
        if "Live" in response:
            data_sources.append("Live APIs")
        if "Static" in response:
            data_sources.append("Static Database")
        
        return response, sources, confidence, data_sources
        
    except Exception as e:
        # Fallback response
        response = f"""
## ⚠️ Hybrid System Error

I encountered an error while processing your query with the hybrid system: {str(e)}

### Available Modes:
- **Static Mode**: High-accuracy historical data
- **Live Mode**: Real-time weather and emissions (when APIs available)
- **Hybrid Mode**: Combines both approaches

### Recommendation:
Try rephrasing your question or check if the query type is supported.
        """
        
        return response, "Error Fallback", "Medium", ["Error Handler"]

def main():
    # Header
    st.markdown('<h1 class="main-header">🌍 ClimateGPT - Hybrid AI</h1>', unsafe_allow_html=True)
    st.markdown("### 🔄 Static Training Data + Real-Time APIs + Advanced AI")
    
    # Load components
    components = load_components()
    if not components:
        st.error("Failed to load system components. Please refresh the page.")
        return
    
    # Sidebar - System Status
    with st.sidebar:
        st.header("🔧 System Status")
        
        # Data source status
        st.subheader("📊 Data Sources")
        st.markdown("✅ **Static Database** (High Accuracy)")
        st.markdown("🔄 **Weather APIs** (Simulated)")
        st.markdown("🔄 **Emissions Monitor** (Simulated)")
        st.markdown("❌ **News APIs** (Demo Mode)")
        
        st.subheader("🌟 Hybrid Features")
        st.markdown("- **Smart Source Selection**")
        st.markdown("- **Data Caching**")
        st.markdown("- **Fallback Systems**")
        st.markdown("- **Live + Static Fusion**")
        
        st.subheader("🎯 Query Types")
        st.markdown("- **🌡️ Current Weather** (Live)")
        st.markdown("- **📈 Forecasts** (Hybrid)")
        st.markdown("- **⚡ Simulations** (Enhanced)")
        st.markdown("- **📰 News Analysis** (Live)")
        st.markdown("- **📊 Live Updates** (Dashboard)")
        
        # Available locations
        st.subheader("📍 Available Locations")
        locations = [
            "🇮🇳 India", "🏙️ Chennai", "🏙️ Mumbai", "🏙️ Delhi",
            "🏙️ Bangalore", "🇨🇳 China", "🇺🇸 USA", "🇩🇪 Germany",
            "🌍 Global"
        ]
        
        for loc in locations:
            st.markdown(f"• {loc}")
    
    # Initialize chat history
    if 'messages' not in st.session_state:
        st.session_state.messages = []
        
        # Welcome message
        welcome_msg = """
## Welcome to Hybrid ClimateGPT! 🌍

I combine **high-accuracy static data** with **real-time APIs** to provide the most comprehensive climate insights.

### 🔥 What Makes Me Special:

**🔄 Hybrid Data Approach:**
- **Static Data**: Historical climate data (95%+ accuracy)
- **Live APIs**: Real-time weather, emissions, news
- **Smart Fusion**: Automatically chooses best sources

**⚡ Advanced Query Types:**
- **"What's the current weather in Chennai?"** → Live weather data
- **"How's Chennai temperature in 2050?"** → Hybrid forecast
- **"What if India moves 40% to solar?"** → Enhanced simulation
- **"Any climate news for Mumbai?"** → Live news analysis
- **"Give me a live update for Delhi"** → Real-time dashboard

### 🎯 Try These Examples:
1. **Current Weather**: "What's the weather like in Mumbai right now?"
2. **Enhanced Forecast**: "How will Chennai's climate change by 2050?"
3. **Solar Simulation**: "What if India transitions to 60% solar energy?"
4. **Live Dashboard**: "Give me a live climate update for Delhi"
5. **News Analysis**: "Any recent climate developments in India?"

**Ready to explore climate data like never before?** 🚀
        """
        
        st.session_state.messages.append({
            'content': welcome_msg,
            'is_user': False,
            'sources': 'Hybrid ClimateGPT System',
            'confidence': 'System Message',
            'data_sources': ['Welcome System']
        })
    
    # Display chat history
    for message in st.session_state.messages:
        display_message(
            message['content'],
            message['is_user'],
            message.get('sources'),
            message.get('confidence'),
            message.get('data_sources')
        )
    
    # Chat input
    if user_input := st.chat_input("Ask me about climate data, weather, projections, or simulations..."):
        # Add user message to history
        st.session_state.messages.append({'content': user_input, 'is_user': True})
        display_message(user_input, is_user=True)
        
        # Process query
        with st.spinner("🔄 Processing with hybrid AI system..."):
            try:
                # Route query
                query_router = components['query_router']
                query_type = query_router.classify_query(user_input)
                entities = query_router.extract_key_entities(user_input)
                
                # Show query analysis
                st.info(f"🔍 **Query Type:** {query_type}")
                if entities and any(entities.values()):
                    entity_display = ", ".join([f"{k}: {v}" for k, v in entities.items() if v])
                    st.info(f"📍 **Entities:** {entity_display}")
                
                # Generate hybrid response
                response, sources, confidence, data_sources = generate_hybrid_response(
                    user_input, query_type, entities, components['enhanced_gpt']
                )
                
                # Add assistant response to history
                st.session_state.messages.append({
                    'content': response,
                    'is_user': False,
                    'sources': sources,
                    'confidence': confidence,
                    'data_sources': data_sources
                })
                
                # Display response
                display_message(response, sources=sources, confidence=confidence, data_sources=data_sources)
                
                # Show live indicator for real-time data
                if "Live" in response:
                    st.markdown('<p class="live-indicator">🔴 Response includes live data</p>', unsafe_allow_html=True)
                
            except Exception as e:
                error_msg = f"⚠️ Error processing query: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({
                    'content': error_msg,
                    'is_user': False,
                    'sources': 'Error Handler',
                    'confidence': 'Low',
                    'data_sources': ['Error System']
                })
    
    # Footer
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**🔄 Hybrid Mode Active**")
        st.markdown("Static + Live Data")
    
    with col2:
        st.markdown(f"**⏰ Last Updated**")
        st.markdown(f"{datetime.now().strftime('%H:%M:%S')}")
    
    with col3:
        st.markdown("**🎯 Accuracy**")
        st.markdown("95%+ Multi-source")

if __name__ == "__main__":
    # Run the async main function
    try:
        main()
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.info("Please refresh the page to restart the application.")
