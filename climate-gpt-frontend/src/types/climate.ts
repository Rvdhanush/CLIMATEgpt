export interface QueryAnalysis {
  quality_score: number;
  clarity: string;
  suggestions: string[];
  related_queries: string[];
  data_sources: string[];
}

export interface DataSource {
  source: string;
  location: string;
  current_value: number;
  current_year: number;
  uncertainty: number;
  timestamp: string;
  data_type: string;
  confidence: string;
}

export interface ClimateResponse {
  query: string;
  response: string;
  query_analysis: QueryAnalysis;
  data_sources: DataSource[];
  timestamp: string;
}

export interface QueryInputProps {
  onSubmit: (query: string) => void;
  isLoading: boolean;
  suggestions: string[];
  history: string[];
}

export interface ResponseDisplayProps {
  response: ClimateResponse;
}

export interface DataVisualizationProps {
  data: DataSource[];
}
