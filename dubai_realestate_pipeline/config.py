"""
Configuration settings for Dubai Real Estate Pipeline
"""

import os
from typing import Dict, Any

# API Configuration
API_BASE_URL = "https://api.dubaipulse.gov.ae"
AUTH_URL = f"{API_BASE_URL}/oauth/client_credential/accesstoken?grant_type=client_credentials"

# API Endpoints
ENDPOINTS = {
    "transactions": f"{API_BASE_URL}/open/dld/dld_transactions-open-api",
    "land_registry": f"{API_BASE_URL}/open/dld/dld_land_registry-open-api",
    "licenses": f"{API_BASE_URL}/open/dld/dld_real_estate_licenses-open"
}

# Credentials (to be set via environment variables)
API_KEY = os.getenv("DUBAI_API_KEY", "")
API_SECRET = os.getenv("DUBAI_API_SECRET", "")

# Data Processing Configuration
COMMERCIAL_PROPERTY_TYPES = [
    "Commercial Building",
    "Office",
    "Retail",
    "Hotel",
    "Industrial",
    "Warehouse",
    "Commercial Villa",
    "Commercial Plot"
]

# Analysis Configuration
DATE_FORMAT = "%Y-%m-%d"
OUTPUT_DIR = "output"
CACHE_DIR = ".cache"

def get_config() -> Dict[str, Any]:
    """Get the current configuration"""
    return {
        "api_base_url": API_BASE_URL,
        "endpoints": ENDPOINTS,
        "api_key": API_KEY,
        "api_secret": API_SECRET,
        "commercial_types": COMMERCIAL_PROPERTY_TYPES,
        "output_dir": OUTPUT_DIR,
        "cache_dir": CACHE_DIR
    }
