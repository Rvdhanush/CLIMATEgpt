import re
from typing import Dict, List, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QueryRouter:
    """
    Query Router Agent that classifies user queries into different categories
    for specialized processing by different agents.
    """
    
    def __init__(self):
        self.query_patterns = {
            'forecast': [
                r'projection|forecast|predict|future|2030|2040|2050|2100',
                r'what will|how will|temperature.*rise|sea level.*rise',
                r'climate.*change.*future|warming.*scenario',
                r'rcp.*scenario|ssp.*scenario'
            ],
            'policy': [
                r'policy|policies|government|regulation|carbon.*tax',
                r'emissions.*trading|cap.*and.*trade|renewable.*energy.*standard',
                r'effectiveness|impact.*policy|policy.*analysis',
                r'what.*should.*government|policy.*recommendation'
            ],
            'simulation': [
                r'what.*if|scenario|simulation|assume|suppose',
                r'if.*reduce.*emission|if.*achieve.*net.*zero',
                r'compare.*scenario|different.*pathway',
                r'alternative.*future|hypothetical'
            ],
            'data_analysis': [
                r'compare|comparison|vs|versus|difference.*between',
                r'which.*country|which.*region|ranking|top.*countries',
                r'statistics|data|numbers|percentage|rate',
                r'current.*status|present.*situation'
            ],
            'sustainability': [
                r'renewable.*energy|solar|wind|hydro|geothermal',
                r'sustainability|sustainable.*development',
                r'green.*energy|clean.*energy|low.*carbon',
                r'energy.*transition|decarbonization'
            ],
            'general': [
                r'what.*is|explain|define|tell.*me.*about',
                r'how.*does|why.*does|when.*does',
                r'climate.*change|global.*warming|greenhouse.*gas'
            ]
        }
        
        self.priority_order = [
            'simulation', 'forecast', 'policy', 'data_analysis', 
            'sustainability', 'general'
        ]
    
    def classify_query(self, query: str) -> str:
        """
        Classify a user query into one of the predefined categories.
        
        Args:
            query: The user's question or request
            
        Returns:
            The classified query type
        """
        try:
            query_lower = query.lower()
            scores = {}
            
            # Calculate scores for each category
            for category, patterns in self.query_patterns.items():
                score = 0
                for pattern in patterns:
                    matches = re.findall(pattern, query_lower)
                    score += len(matches) * (1 + len(pattern.split()) * 0.1)  # Weight by pattern complexity
                scores[category] = score
            
            # Find the category with highest score
            if not any(scores.values()):
                return 'general'
            
            # Return highest scoring category, with priority order as tiebreaker
            max_score = max(scores.values())
            top_categories = [cat for cat, score in scores.items() if score == max_score]
            
            # Use priority order to break ties
            for priority_cat in self.priority_order:
                if priority_cat in top_categories:
                    logger.info(f"Query classified as: {priority_cat} (score: {max_score})")
                    return priority_cat
            
            # Fallback to first top category
            result = top_categories[0]
            logger.info(f"Query classified as: {result} (score: {max_score})")
            return result
            
        except Exception as e:
            logger.error(f"Error classifying query: {str(e)}")
            return 'general'
    
    def extract_key_entities(self, query: str) -> Dict[str, List[str]]:
        """
        Extract key entities from the query for better processing.
        
        Args:
            query: The user's question
            
        Returns:
            Dictionary with extracted entities
        """
        entities = {
            'locations': [],
            'timeframes': [],
            'scenarios': [],
            'technologies': [],
            'metrics': []
        }
        
        # Location patterns
        location_patterns = [
            r'\b(?:india|china|usa|united states|europe|germany|france|uk|united kingdom|japan|brazil|australia|canada|russia|south korea|italy|spain|mexico|indonesia|netherlands|sweden|norway|denmark|finland|switzerland|austria|belgium|poland|czech republic|hungary|portugal|greece|ireland|new zealand|singapore|south africa|nigeria|egypt|turkey|saudi arabia|uae|israel|thailand|vietnam|philippines|malaysia|chile|argentina|colombia|peru|venezuela|ecuador|bolivia|uruguay|paraguay|guyana|suriname|french guiana)\b',
            r'\b(?:chennai|mumbai|delhi|bangalore|kolkata|hyderabad|mumbai|pune|ahmedabad|jaipur|lucknow|kanpur|nagpur|indore|thane|bhopal|visakhapatnam|pimpri|patna|vadodara|ghaziabad|ludhiana|agra|nashik|faridabad|meerut|rajkot|kalyan|vasai|varanasi|srinagar|aurangabad|noida|solapur|ranchi|howrah|coimbatore|raipur|jabalpur|gwalior|vijayawada|jodhpur|madurai|raipur|kota|guwahati|chandigarh|solapur|tiruchirappalli|bareilly|mysore|tiruppur|gurgaon|aligarh|moradabad|jalandhar|bhubaneswar|salem|warangal|guntur|bhiwandi|saharanpur|gorakhpur|bikaner|amravati|noida|jamshedpur|bhilai|cuttack|firozabad|kochi|bhavnagar|dehradun|durgapur|asansol|nanded|kolhapur|ajmer|akola|gulbarga|jamnagar|ujjain|loni|siliguri|jhansi|ulhasnagar|nellore|jammu|sangli|miraj|belgaum|mangalore|tirunelveli|malegaon|gaya|jalgaon|udaipur|maheshtala)\b',
            r'\b(?:asia|africa|america|europe|oceania|antarctica|arctic|antarctic)\b'
        ]
        
        # Timeframe patterns
        timeframe_patterns = [
            r'\b(?:2025|2030|2035|2040|2045|2050|2060|2070|2080|2090|2100)\b',
            r'\b(?:next decade|next 20 years|next 50 years|next century|by 2050|by 2100)\b'
        ]
        
        # Scenario patterns
        scenario_patterns = [
            r'\b(?:rcp\s*[0-9.]+|ssp\s*[0-9]+)\b',
            r'\b(?:business as usual|baseline|reference|low emission|high emission|net zero|carbon neutral)\b'
        ]
        
        # Technology patterns
        technology_patterns = [
            r'\b(?:solar|wind|hydro|geothermal|nuclear|coal|gas|oil|renewable|fossil fuel|battery|storage|grid|electric vehicle|ev)\b'
        ]
        
        # Metric patterns
        metric_patterns = [
            r'\b(?:temperature|emission|co2|carbon|sea level|precipitation|drought|flood|storm|hurricane|typhoon|heat wave|cold wave)\b'
        ]
        
        query_lower = query.lower()
        
        # Extract entities
        for pattern in location_patterns:
            matches = re.findall(pattern, query_lower)
            entities['locations'].extend(matches)
        
        for pattern in timeframe_patterns:
            matches = re.findall(pattern, query_lower)
            entities['timeframes'].extend(matches)
        
        for pattern in scenario_patterns:
            matches = re.findall(pattern, query_lower)
            entities['scenarios'].extend(matches)
        
        for pattern in technology_patterns:
            matches = re.findall(pattern, query_lower)
            entities['technologies'].extend(matches)
        
        for pattern in metric_patterns:
            matches = re.findall(pattern, query_lower)
            entities['metrics'].extend(matches)
        
        # Remove duplicates and empty strings
        for key in entities:
            entities[key] = list(set([e.strip() for e in entities[key] if e.strip()]))
        
        return entities
    
    def get_routing_instructions(self, query_type: str, entities: Dict[str, List[str]]) -> Dict[str, Any]:
        """
        Get specific instructions for each agent based on query type and entities.
        
        Args:
            query_type: The classified query type
            entities: Extracted entities from the query
            
        Returns:
            Routing instructions for agents
        """
        instructions = {
            'query_type': query_type,
            'entities': entities,
            'agent_instructions': {}
        }
        
        if query_type == 'simulation':
            instructions['agent_instructions'] = {
                'simulation_agent': {
                    'priority': 'high',
                    'task': 'Run what-if scenario analysis',
                    'parameters': {
                        'scenarios': entities.get('scenarios', []),
                        'timeframes': entities.get('timeframes', []),
                        'locations': entities.get('locations', [])
                    }
                },
                'data_agent': {
                    'priority': 'medium',
                    'task': 'Retrieve baseline data for simulation'
                }
            }
        
        elif query_type == 'forecast':
            instructions['agent_instructions'] = {
                'data_agent': {
                    'priority': 'high',
                    'task': 'Retrieve climate projection data',
                    'parameters': {
                        'timeframes': entities.get('timeframes', []),
                        'scenarios': entities.get('scenarios', []),
                        'metrics': entities.get('metrics', [])
                    }
                },
                'simulation_agent': {
                    'priority': 'medium',
                    'task': 'Process and interpret projection data'
                }
            }
        
        elif query_type == 'policy':
            instructions['agent_instructions'] = {
                'data_agent': {
                    'priority': 'high',
                    'task': 'Retrieve policy analysis and effectiveness data',
                    'parameters': {
                        'locations': entities.get('locations', []),
                        'technologies': entities.get('technologies', [])
                    }
                },
                'answer_composer': {
                    'priority': 'medium',
                    'task': 'Provide policy recommendations and analysis'
                }
            }
        
        elif query_type == 'data_analysis':
            instructions['agent_instructions'] = {
                'data_agent': {
                    'priority': 'high',
                    'task': 'Retrieve comparative data and statistics',
                    'parameters': {
                        'locations': entities.get('locations', []),
                        'metrics': entities.get('metrics', []),
                        'technologies': entities.get('technologies', [])
                    }
                }
            }
        
        elif query_type == 'sustainability':
            instructions['agent_instructions'] = {
                'data_agent': {
                    'priority': 'high',
                    'task': 'Retrieve sustainability and renewable energy data',
                    'parameters': {
                        'technologies': entities.get('technologies', []),
                        'locations': entities.get('locations', [])
                    }
                }
            }
        
        else:  # general
            instructions['agent_instructions'] = {
                'data_agent': {
                    'priority': 'high',
                    'task': 'Retrieve general climate information'
                }
            }
        
        return instructions
