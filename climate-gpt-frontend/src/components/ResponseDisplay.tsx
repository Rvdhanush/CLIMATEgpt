import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  Brain, 
  MapPin, 
  Clock, 
  ChevronDown,
  ChevronUp,
  BarChart3,
  Database
} from 'lucide-react';
import { ResponseDisplayProps } from '../types/climate';

const ResponseDisplay: React.FC<ResponseDisplayProps> = ({ response }) => {
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['sources']));

  const toggleSection = (section: string) => {
    const newExpanded = new Set(expandedSections);
    if (newExpanded.has(section)) {
      newExpanded.delete(section);
    } else {
      newExpanded.add(section);
    }
    setExpandedSections(newExpanded);
  };

  return (
    <div className="space-y-6">
      {/* Main Response */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="climate-card p-6 border-l-4 border-l-blue-500"
      >
        <div className="flex items-start gap-4">
          <div className="flex-shrink-0">
            <div className="w-12 h-12 bg-gradient-to-br from-blue-100 to-green-100 rounded-full flex items-center justify-center shadow-lg">
              <Brain className="w-6 h-6 text-blue-600" />
            </div>
          </div>
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-4">
              <h3 className="text-xl font-bold text-gray-800 gradient-text">AI Climate Analysis</h3>
              <span className="text-xs text-gray-500 flex items-center gap-1 bg-gray-100 px-2 py-1 rounded-full">
                <Clock className="w-3 h-3" />
                {new Date(response.timestamp).toLocaleTimeString()}
              </span>
            </div>
            <div className="prose prose-lg max-w-none text-gray-800 bg-gradient-to-br from-slate-50 to-blue-50 p-6 rounded-xl border border-gray-200 shadow-sm">
              {response.response.split('\n').map((paragraph, index) => {
                // Skip empty lines
                if (!paragraph.trim()) return null;
                
                // Handle different markdown elements
                if (paragraph.startsWith('### ')) {
                  return (
                    <h3 key={index} className="text-xl font-bold text-gray-900 mt-8 mb-6 flex items-center gap-3 bg-white p-4 rounded-xl shadow-md border-l-4 border-l-blue-500">
                      <span className="text-blue-500 text-2xl">🤖</span>
                      {paragraph.replace('### ', '')}
                    </h3>
                  );
                }
                
                if (paragraph.startsWith('**') && paragraph.includes('**')) {
                  const parts = paragraph.split('**');
                  return (
                    <div key={index} className="mb-6 p-4 bg-white rounded-xl border border-gray-200 shadow-sm">
                      <span className="font-bold text-gray-900 text-lg">{parts[1]}</span>
                      <span className="text-gray-700 ml-2 text-base">{parts[2]}</span>
                    </div>
                  );
                }
                
                if (paragraph.startsWith('#### ')) {
                  return (
                    <h4 key={index} className="text-lg font-semibold text-gray-800 mt-6 mb-4 flex items-center gap-2 bg-yellow-50 p-3 rounded-lg border border-yellow-200">
                      <span className="text-yellow-500">💡</span>
                      {paragraph.replace('#### ', '')}
                    </h4>
                  );
                }
                
                if (paragraph.startsWith('1. ') || paragraph.startsWith('2. ') || paragraph.startsWith('3. ')) {
                  return (
                    <div key={index} className="ml-6 mb-4 flex items-start gap-4 p-3 bg-white rounded-lg border border-gray-100 shadow-sm">
                      <span className="text-blue-500 mt-1 font-bold text-lg">•</span>
                      <span className="text-gray-700 leading-relaxed text-base">{paragraph.substring(3)}</span>
                    </div>
                  );
                }
                
                // Regular paragraph
                return (
                  <p key={index} className="mb-5 last:mb-0 text-gray-800 leading-relaxed p-4 bg-white rounded-lg border border-gray-100 shadow-sm text-base font-medium">
                    {paragraph}
                  </p>
                );
              })}
            </div>
          </div>
        </div>
      </motion.div>


      {/* Data Sources */}
      {response.data_sources && response.data_sources.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="climate-card p-6"
        >
          <button
            onClick={() => toggleSection('sources')}
            className="w-full flex items-center justify-between text-left"
          >
            <div className="flex items-center gap-3">
              <Database className="w-5 h-5 text-purple-600" />
              <h3 className="text-lg font-semibold text-gray-800">Data Sources</h3>
              <span className="px-2 py-1 bg-purple-100 text-purple-700 rounded-full text-xs">
                {response.data_sources.length}
              </span>
            </div>
            {expandedSections.has('sources') ? (
              <ChevronUp className="w-5 h-5 text-gray-400" />
            ) : (
              <ChevronDown className="w-5 h-5 text-gray-400" />
            )}
          </button>

          {expandedSections.has('sources') && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              className="mt-4 space-y-3"
            >
              {response.data_sources.map((source, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <MapPin className="w-4 h-4 text-gray-500" />
                      <span className="font-medium text-gray-800">{source.location}</span>
                      <span className="text-sm text-gray-500">({source.current_year})</span>
                    </div>
                    <span className={`px-2 py-1 rounded-full text-xs ${
                      source.confidence.includes('High') ? 'bg-green-100 text-green-700' :
                      source.confidence.includes('Medium') ? 'bg-yellow-100 text-yellow-700' :
                      'bg-red-100 text-red-700'
                    }`}>
                      {source.confidence}
                    </span>
                  </div>
                  
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                      <span className="text-gray-500">Value:</span>
                      <span className="ml-1 font-medium">{source.current_value.toFixed(2)}</span>
                    </div>
                    <div>
                      <span className="text-gray-500">Uncertainty:</span>
                      <span className="ml-1 font-medium">±{source.uncertainty.toFixed(2)}</span>
                    </div>
                    <div>
                      <span className="text-gray-500">Type:</span>
                      <span className="ml-1 font-medium">{source.data_type}</span>
                    </div>
                    <div>
                      <span className="text-gray-500">Source:</span>
                      <span className="ml-1 font-medium">{source.source}</span>
                    </div>
                  </div>
                </div>
              ))}
            </motion.div>
          )}
        </motion.div>
      )}
    </div>
  );
};

export default ResponseDisplay;
