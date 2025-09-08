"""
FastAPI Backend for ClimateGPT Frontend
Connects React frontend with Python ClimateGPT system
"""

import asyncio
import sys
import os
from typing import Dict, Any
from datetime import datetime
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import ClimateGPT components
from agents.query_router import QueryRouter
from enhanced_climate_gpt import EnhancedClimateGPT

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="ClimateGPT API",
    description="AI-powered climate insights with real-time data and projections",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://localhost:3001",
        "https://*.vercel.app",  # Vercel deployments
        "https://climate-gpt.vercel.app",  # Your specific Vercel domain
        "https://*.onrender.com",  # Render deployments
        "https://climate-gpt-api.onrender.com",  # Your specific Render domain
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ClimateGPT components
query_router = QueryRouter()
enhanced_gpt = EnhancedClimateGPT()

# Pydantic models
class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    query: str
    response: str
    query_analysis: Dict[str, Any]
    data_sources: list
    timestamp: str

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "ClimateGPT API is running!",
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

# Main query endpoint
@app.post("/api/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a climate query and return AI-powered response
    """
    try:
        logger.info(f"Processing query: {request.query}")
        
        # Classify query and extract entities
        query_type = query_router.classify_query(request.query)
        entities = query_router.extract_key_entities(request.query)
        
        logger.info(f"Query type: {query_type}, Entities: {entities}")
        
        # Generate enhanced response
        response = await enhanced_gpt.generate_enhanced_response(
            request.query, 
            query_type, 
            entities
        )
        
        # Parse the response to extract structured data
        data_sources = []
        
        # Try to extract data sources from response
        if "data_sources" in response.lower():
            # This is a simplified extraction - improve based on actual response format
            data_sources = [
                {
                    "source": "ClimateGPT System",
                    "location": "Global",
                    "current_value": 0.0,
                    "current_year": 2024,
                    "uncertainty": 0.1,
                    "timestamp": datetime.now().isoformat(),
                    "data_type": "climate_analysis",
                    "confidence": "High"
                }
            ]
        
        return QueryResponse(
            query=request.query,
            response=response,
            query_analysis={},  # Empty query analysis
            data_sources=data_sources,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing query: {str(e)}"
        )

# Get suggested queries
@app.get("/api/suggestions")
async def get_suggestions():
    """
    Get suggested climate queries
    """
    return {
        "suggestions": [
            "What's Chennai temperature?",
            "Climate data for Mumbai",
            "Why is Delhi warming faster?",
            "What if India moves 60% to solar energy?",
            "Climate projections for Bangalore",
            "How is climate change affecting India?",
            "What are the renewable energy trends?",
            "Sea level rise projections",
            "Carbon emissions data",
            "Temperature trends analysis"
        ]
    }

# Get system status
@app.get("/api/status")
async def get_status():
    """
    Get system status and capabilities
    """
    return {
        "status": "operational",
        "capabilities": [
            "Real-time climate data",
            "AI-powered analysis",
            "Location-specific insights",
            "Climate projections",
            "Sustainability analysis",
            "Data visualization"
        ],
        "data_sources": [
            "Berkeley Earth",
            "IPCC Reports",
            "World Bank",
            "IEA Data",
            "Carbon Monitor"
        ],
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    logger.info("Starting ClimateGPT API server...")
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
