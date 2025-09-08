import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Brain, 
  Globe, 
  TrendingUp, 
  Zap, 
  Send, 
  Loader2,
  Sparkles,
  BarChart3,
  MapPin,
  Clock
} from 'lucide-react';
import QueryInput from './components/QueryInput';
import ResponseDisplay from './components/ResponseDisplay';
import DataVisualization from './components/DataVisualization';
import Header from './components/Header';
import { ClimateResponse } from './types/climate';

function App() {
  const [query, setQuery] = useState('');
  const [response, setResponse] = useState<ClimateResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [queryHistory, setQueryHistory] = useState<string[]>([]);

  const handleQuerySubmit = async (newQuery: string) => {
    if (!newQuery.trim()) return;
    
    setIsLoading(true);
    setQuery(newQuery);
    setQueryHistory(prev => [newQuery, ...prev.slice(0, 4)]);
    
    try {
      const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
      const response = await fetch(`${API_URL}/api/query`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query: newQuery }),
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const data = await response.json();
      setResponse(data);
    } catch (error) {
      console.error('Error fetching response:', error);
      setResponse({
        query: newQuery,
        response: 'Sorry, there was an error processing your request. Please try again.',
        query_analysis: {
          quality_score: 0,
          clarity: 'Error occurred',
          suggestions: ['Please try again'],
          related_queries: [],
          data_sources: []
        },
        data_sources: [],
        timestamp: new Date().toISOString()
      });
    } finally {
      setIsLoading(false);
    }
  };

  const suggestedQueries = [
    "What's Chennai temperature?",
    "Climate data for Mumbai",
    "Why is Delhi warming faster?",
    "What if India moves 60% to solar energy?",
    "Climate projections for Bangalore"
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-green-50">
      <Header />
      
      <main className="container mx-auto px-4 py-8">
        {/* Hero Section */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center mb-12"
        >
          <div className="flex items-center justify-center mb-6">
            <div className="relative">
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
                className="absolute inset-0"
              >
                <Globe className="w-16 h-16 text-blue-500/20" />
              </motion.div>
              <Brain className="w-16 h-16 text-blue-600" />
            </div>
          </div>
          
          <h1 className="text-5xl font-bold gradient-text mb-4">
            ClimateGPT
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
            AI-powered climate insights with real-time data, projections, and sustainability analysis
          </p>
          
          <div className="flex flex-wrap justify-center gap-4 text-sm text-gray-500">
            <div className="flex items-center gap-2">
              <Zap className="w-4 h-4 text-yellow-500" />
              Real-time Data
            </div>
            <div className="flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-green-500" />
              Climate Projections
            </div>
            <div className="flex items-center gap-2">
              <BarChart3 className="w-4 h-4 text-blue-500" />
              Data Visualization
            </div>
          </div>
        </motion.div>

        {/* Query Input */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.2 }}
          className="max-w-4xl mx-auto mb-8"
        >
          <QueryInput 
            onSubmit={handleQuerySubmit}
            isLoading={isLoading}
            suggestions={suggestedQueries}
            history={queryHistory}
          />
        </motion.div>

        {/* Response Display */}
        <AnimatePresence>
          {response && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.5 }}
              className="max-w-6xl mx-auto"
            >
              <ResponseDisplay response={response} />
            </motion.div>
          )}
        </AnimatePresence>

        {/* Data Visualization */}
        {response && response.data_sources && response.data_sources.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
            className="max-w-6xl mx-auto mt-8"
          >
            <DataVisualization data={response.data_sources} />
          </motion.div>
        )}

        {/* Loading State */}
        {isLoading && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="max-w-4xl mx-auto text-center py-12"
          >
            <div className="climate-card p-8">
              <Loader2 className="w-12 h-12 text-blue-500 animate-spin mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-gray-700 mb-2">
                Analyzing your query...
              </h3>
              <p className="text-gray-500">
                Our AI is processing climate data and generating insights
              </p>
            </div>
          </motion.div>
        )}
      </main>

      {/* Footer */}
      <footer className="mt-16 py-8 border-t border-gray-200/50">
        <div className="container mx-auto px-4 text-center text-gray-500">
          <p>Powered by Mistral 7B + QLoRA • Real-time Climate Data • AI-Powered Insights</p>
        </div>
      </footer>
    </div>
  );
}

export default App;