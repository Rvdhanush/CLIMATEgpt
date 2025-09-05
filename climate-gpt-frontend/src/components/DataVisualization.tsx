import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  BarChart3, 
  TrendingUp, 
  MapPin, 
  Calendar,
  Thermometer,
  Droplets,
  Wind,
  Sun
} from 'lucide-react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { DataVisualizationProps } from '../types/climate';

const DataVisualization: React.FC<DataVisualizationProps> = ({ data }) => {
  const [selectedChart, setSelectedChart] = useState<'line' | 'bar'>('line');

  if (!data || data.length === 0) {
    return null;
  }

  // Process data for visualization
  const chartData = data.map((item, index) => ({
    name: item.location,
    value: item.current_value,
    uncertainty: item.uncertainty,
    year: item.current_year,
    confidence: item.confidence.includes('High') ? 100 : item.confidence.includes('Medium') ? 70 : 40
  }));

  const getDataTypeIcon = (dataType: string) => {
    if (dataType.includes('temperature')) return <Thermometer className="w-4 h-4" />;
    if (dataType.includes('emissions')) return <Wind className="w-4 h-4" />;
    if (dataType.includes('renewable')) return <Sun className="w-4 h-4" />;
    return <BarChart3 className="w-4 h-4" />;
  };

  const getDataTypeColor = (dataType: string) => {
    if (dataType.includes('temperature')) return '#ef4444';
    if (dataType.includes('emissions')) return '#f59e0b';
    if (dataType.includes('renewable')) return '#10b981';
    return '#3b82f6';
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="climate-card p-6"
    >
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <BarChart3 className="w-6 h-6 text-blue-600" />
          <h3 className="text-xl font-semibold text-gray-800">Data Visualization</h3>
        </div>
        
        <div className="flex gap-2">
          <button
            onClick={() => setSelectedChart('line')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              selectedChart === 'line' 
                ? 'bg-blue-500 text-white' 
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            Line Chart
          </button>
          <button
            onClick={() => setSelectedChart('bar')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              selectedChart === 'bar' 
                ? 'bg-blue-500 text-white' 
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            Bar Chart
          </button>
        </div>
      </div>

      {/* Chart */}
      <div className="h-80 mb-6">
        <ResponsiveContainer width="100%" height="100%">
          {selectedChart === 'line' ? (
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis 
                dataKey="name" 
                stroke="#6b7280"
                fontSize={12}
                tick={{ fill: '#6b7280' }}
              />
              <YAxis 
                stroke="#6b7280"
                fontSize={12}
                tick={{ fill: '#6b7280' }}
              />
              <Tooltip 
                contentStyle={{
                  backgroundColor: 'white',
                  border: '1px solid #e5e7eb',
                  borderRadius: '8px',
                  boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                }}
                formatter={(value: any, name: string) => [
                  `${value.toFixed(2)}`,
                  name === 'value' ? 'Value' : name
                ]}
              />
              <Line 
                type="monotone" 
                dataKey="value" 
                stroke="#3b82f6" 
                strokeWidth={3}
                dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4 }}
                activeDot={{ r: 6, stroke: '#3b82f6', strokeWidth: 2 }}
              />
            </LineChart>
          ) : (
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis 
                dataKey="name" 
                stroke="#6b7280"
                fontSize={12}
                tick={{ fill: '#6b7280' }}
              />
              <YAxis 
                stroke="#6b7280"
                fontSize={12}
                tick={{ fill: '#6b7280' }}
              />
              <Tooltip 
                contentStyle={{
                  backgroundColor: 'white',
                  border: '1px solid #e5e7eb',
                  borderRadius: '8px',
                  boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                }}
                formatter={(value: any, name: string) => [
                  `${value.toFixed(2)}`,
                  name === 'value' ? 'Value' : name
                ]}
              />
              <Bar 
                dataKey="value" 
                fill="#3b82f6"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>

      {/* Data Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {data.map((item, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="bg-gradient-to-br from-white to-gray-50 rounded-lg p-4 border border-gray-200"
          >
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                {getDataTypeIcon(item.data_type)}
                <span className="text-sm font-medium text-gray-700">
                  {item.data_type.split('_').pop()?.toUpperCase()}
                </span>
              </div>
              <div 
                className="w-3 h-3 rounded-full"
                style={{ backgroundColor: getDataTypeColor(item.data_type) }}
              ></div>
            </div>
            
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <MapPin className="w-4 h-4 text-gray-500" />
                <span className="text-sm text-gray-600">{item.location}</span>
              </div>
              
              <div className="text-2xl font-bold text-gray-800">
                {item.current_value.toFixed(2)}
              </div>
              
              <div className="flex items-center justify-between text-xs text-gray-500">
                <span>±{item.uncertainty.toFixed(2)}</span>
                <span className="flex items-center gap-1">
                  <Calendar className="w-3 h-3" />
                  {item.current_year}
                </span>
              </div>
              
              <div className="text-xs text-gray-500">
                {item.source}
              </div>
            </div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
};

export default DataVisualization;
