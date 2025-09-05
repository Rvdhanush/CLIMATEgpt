"""
Model configuration and constants for ClimateGPT.
"""

# Model configurations
MISTRAL_CONFIG = {
    "model_name": "mistralai/Mistral-7B-v0.1",
    "max_length": 2048,
    "temperature": 0.7,
    "top_p": 0.9,
    "repetition_penalty": 1.1,
    "do_sample": True
}

# QLoRA configuration
QLORA_CONFIG = {
    "r": 16,  # Rank
    "lora_alpha": 32,  # Scaling parameter
    "lora_dropout": 0.1,
    "target_modules": [
        "q_proj",
        "k_proj", 
        "v_proj",
        "o_proj",
        "gate_proj",
        "up_proj",
        "down_proj"
    ],
    "task_type": "CAUSAL_LM",
    "inference_mode": False
}

# Quantization configuration
QUANTIZATION_CONFIG = {
    "load_in_4bit": True,
    "bnb_4bit_use_double_quant": True,
    "bnb_4bit_quant_type": "nf4",
    "bnb_4bit_compute_dtype": "float16"
}

# Training configuration
TRAINING_CONFIG = {
    "output_dir": "./adapters/climate-mistral-qlora",
    "num_train_epochs": 3,
    "per_device_train_batch_size": 4,
    "gradient_accumulation_steps": 4,
    "warmup_steps": 100,
    "learning_rate": 2e-4,
    "fp16": True,
    "logging_steps": 10,
    "save_steps": 500,
    "evaluation_strategy": "no",
    "save_strategy": "steps",
    "load_best_model_at_end": False,
    "report_to": None,
    "remove_unused_columns": False
}

# RAG configuration
RAG_CONFIG = {
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "vector_db_path": "./vector_db",
    "chunk_size": 512,
    "chunk_overlap": 50,
    "top_k": 5,
    "similarity_threshold": 0.7
}

# Climate data configuration
CLIMATE_DATA_CONFIG = {
    "temperature": {
        "base_warming_rate": 0.02,  # °C per year
        "climate_sensitivity": 3.0,  # °C per CO2 doubling
        "co2_doubling_threshold": 560  # ppm
    },
    "emissions": {
        "current_global_emissions": 40000,  # Mt CO2/year
        "population_growth_rate": 0.01,  # 1% per year
        "gdp_emissions_intensity": 0.3  # kg CO2 per $ GDP
    },
    "sea_level": {
        "current_rise_rate": 3.3,  # mm/year
        "thermal_expansion_factor": 0.4,
        "ice_melt_factor": 0.6
    },
    "renewable_energy": {
        "current_share": 0.28,  # 28% globally
        "learning_rate": 0.15,  # 15% cost reduction per doubling
        "max_potential": 0.95  # 95% maximum share
    }
}

# Simulation parameters
SIMULATION_CONFIG = {
    "scenarios": {
        "RCP2.6": {
            "warming_rate": 0.3,  # °C per decade
            "sea_level_rate": 2.0,  # mm/year
            "description": "Low emissions scenario"
        },
        "RCP4.5": {
            "warming_rate": 0.5,  # °C per decade
            "sea_level_rate": 4.0,  # mm/year
            "description": "Intermediate emissions scenario"
        },
        "RCP8.5": {
            "warming_rate": 0.8,  # °C per decade
            "sea_level_rate": 8.0,  # mm/year
            "description": "High emissions scenario"
        }
    },
    "policy_types": {
        "carbon_tax": {
            "emission_reduction": 0.15,  # 15% reduction
            "cost_per_tonne": 50,  # $50/tonne CO2
            "implementation_time": 2  # years
        },
        "renewable_energy": {
            "emission_reduction": 0.25,  # 25% reduction
            "cost_per_mwh": 0.05,  # $0.05/kWh additional cost
            "implementation_time": 5  # years
        },
        "energy_efficiency": {
            "emission_reduction": 0.20,  # 20% reduction
            "cost_per_unit": 0.10,  # 10% additional cost
            "implementation_time": 3  # years
        }
    }
}

# Query classification patterns
QUERY_PATTERNS = {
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

# Sample climate data for demonstration
SAMPLE_CLIMATE_DATA = {
    "countries": [
        "Global", "India", "China", "USA", "Germany", "Brazil", 
        "Japan", "Russia", "Australia", "Canada", "France", "UK"
    ],
    "metrics": {
        "temperature": ["temperature_celsius", "anomaly"],
        "emissions": ["co2_emissions_mt", "per_capita_emissions"],
        "renewable_energy": ["solar_capacity_gw", "wind_capacity_gw", "hydro_capacity_gw", "total_renewable_gw"],
        "sea_level": ["global_mean_sea_level_mm", "anomaly_mm"]
    },
    "time_range": {
        "start_year": 1990,
        "end_year": 2023,
        "projection_start": 2024,
        "projection_end": 2100
    }
}

# Visualization configuration
VISUALIZATION_CONFIG = {
    "color_palettes": {
        "climate": ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"],
        "temperature": ["#2166ac", "#4393c3", "#92c5de", "#d1e5f0", "#f7f7f7", "#fddbc7", "#f4a582", "#d6604d", "#b2182b"],
        "emissions": ["#2ca02c", "#ff7f0e", "#d62728", "#9467bd", "#8c564b"],
        "renewable": ["#2ca02c", "#1f77b4", "#ff7f0e", "#d62728", "#9467bd"]
    },
    "chart_height": 500,
    "template": "plotly_white"
}

# API endpoints for external data
API_ENDPOINTS = {
    "world_bank": "https://api.worldbank.org/v2/country/{country}/indicator/{indicator}?format=json&date=2010:2023",
    "noaa": "https://www.ncei.noaa.gov/data/global-summary-of-the-day/access/",
    "ipcc": "https://www.ipcc.ch/reports/",
    "iea": "https://www.iea.org/data-and-statistics",
    "unfccc": "https://unfccc.int/process-and-meetings/transparency-and-reporting"
}

# Error messages
ERROR_MESSAGES = {
    "model_loading": "Failed to load the climate model. Please check your configuration.",
    "data_retrieval": "Unable to retrieve climate data. Please try again later.",
    "simulation_error": "Simulation failed. Please check your query parameters.",
    "visualization_error": "Unable to create visualization. Please check your data.",
    "general_error": "An unexpected error occurred. Please try again."
}

# Success messages
SUCCESS_MESSAGES = {
    "model_loaded": "Climate model loaded successfully.",
    "data_retrieved": "Climate data retrieved successfully.",
    "simulation_complete": "Simulation completed successfully.",
    "visualization_created": "Visualization created successfully."
}
