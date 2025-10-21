"""
Data fetching module for Dubai Land Department APIs
"""

import requests
import json
import os
from typing import Optional, Dict, List, Any
from datetime import datetime
import logging
import time

from .auth import DubaiAPIAuth
from .config import ENDPOINTS, CACHE_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DubaiDataFetcher:
    """
    Fetches data from Dubai Land Department APIs
    """

    def __init__(self, auth: Optional[DubaiAPIAuth] = None, use_cache: bool = True):
        """
        Initialize the data fetcher

        Args:
            auth: Authentication handler (creates new one if not provided)
            use_cache: Whether to use cached data when available
        """
        self.auth = auth or DubaiAPIAuth()
        self.use_cache = use_cache
        self.cache_dir = CACHE_DIR

        if use_cache:
            os.makedirs(self.cache_dir, exist_ok=True)

    def fetch_transactions(self,
                          start_date: Optional[str] = None,
                          end_date: Optional[str] = None,
                          limit: int = 1000,
                          offset: int = 0) -> Optional[Dict[str, Any]]:
        """
        Fetch transaction data from DLD Transactions API

        Args:
            start_date: Start date for filtering (YYYY-MM-DD)
            end_date: End date for filtering (YYYY-MM-DD)
            limit: Maximum number of records to fetch
            offset: Offset for pagination

        Returns:
            Dictionary containing transaction data or None if request fails
        """
        params = {
            "limit": limit,
            "offset": offset
        }

        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date

        return self._fetch_data("transactions", params)

    def fetch_land_registry(self,
                           limit: int = 1000,
                           offset: int = 0) -> Optional[Dict[str, Any]]:
        """
        Fetch land registry data from DLD Land Registry API

        Args:
            limit: Maximum number of records to fetch
            offset: Offset for pagination

        Returns:
            Dictionary containing land registry data or None if request fails
        """
        params = {
            "limit": limit,
            "offset": offset
        }

        return self._fetch_data("land_registry", params)

    def fetch_licenses(self,
                      limit: int = 1000,
                      offset: int = 0) -> Optional[Dict[str, Any]]:
        """
        Fetch real estate licenses data

        Args:
            limit: Maximum number of records to fetch
            offset: Offset for pagination

        Returns:
            Dictionary containing licenses data or None if request fails
        """
        params = {
            "limit": limit,
            "offset": offset
        }

        return self._fetch_data("licenses", params)

    def _fetch_data(self,
                    endpoint_key: str,
                    params: Optional[Dict[str, Any]] = None,
                    max_retries: int = 3) -> Optional[Dict[str, Any]]:
        """
        Generic method to fetch data from an API endpoint

        Args:
            endpoint_key: Key for the endpoint in ENDPOINTS config
            params: Query parameters
            max_retries: Maximum number of retry attempts

        Returns:
            Dictionary containing API response or None if request fails
        """
        if endpoint_key not in ENDPOINTS:
            logger.error(f"Unknown endpoint: {endpoint_key}")
            return None

        url = ENDPOINTS[endpoint_key]

        # Check cache first
        if self.use_cache:
            cached_data = self._get_cached_data(endpoint_key, params)
            if cached_data:
                logger.info(f"Using cached data for {endpoint_key}")
                return cached_data

        # Fetch from API
        headers = self.auth.get_auth_headers()
        if not headers.get("Authorization"):
            logger.error("No valid authorization token available")
            return None

        for attempt in range(max_retries):
            try:
                logger.info(f"Fetching data from {endpoint_key} (attempt {attempt + 1}/{max_retries})...")

                response = requests.get(
                    url,
                    headers=headers,
                    params=params,
                    timeout=60
                )

                response.raise_for_status()

                data = response.json()

                # Cache the response
                if self.use_cache:
                    self._cache_data(endpoint_key, params, data)

                logger.info(f"Successfully fetched data from {endpoint_key}")
                return data

            except requests.exceptions.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")

                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"Failed to fetch data from {endpoint_key} after {max_retries} attempts")
                    return None

        return None

    def _get_cache_key(self, endpoint_key: str, params: Optional[Dict[str, Any]]) -> str:
        """Generate a cache key based on endpoint and parameters"""
        params_str = json.dumps(params or {}, sort_keys=True)
        return f"{endpoint_key}_{hash(params_str)}.json"

    def _get_cached_data(self, endpoint_key: str, params: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Retrieve cached data if available and not expired"""
        cache_key = self._get_cache_key(endpoint_key, params)
        cache_path = os.path.join(self.cache_dir, cache_key)

        if not os.path.exists(cache_path):
            return None

        # Check if cache is less than 24 hours old
        cache_age = time.time() - os.path.getmtime(cache_path)
        if cache_age > 86400:  # 24 hours
            logger.info(f"Cache expired for {endpoint_key}")
            return None

        try:
            with open(cache_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to read cache: {e}")
            return None

    def _cache_data(self, endpoint_key: str, params: Optional[Dict[str, Any]], data: Dict[str, Any]):
        """Cache API response data"""
        cache_key = self._get_cache_key(endpoint_key, params)
        cache_path = os.path.join(self.cache_dir, cache_key)

        try:
            with open(cache_path, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info(f"Cached data for {endpoint_key}")
        except Exception as e:
            logger.warning(f"Failed to cache data: {e}")

    def fetch_all_commercial_properties(self, batch_size: int = 1000) -> List[Dict[str, Any]]:
        """
        Fetch all commercial properties from land registry with pagination

        Args:
            batch_size: Number of records per batch

        Returns:
            List of all commercial property records
        """
        all_properties = []
        offset = 0

        while True:
            logger.info(f"Fetching batch at offset {offset}...")
            data = self.fetch_land_registry(limit=batch_size, offset=offset)

            if not data or "data" not in data:
                break

            records = data.get("data", [])
            if not records:
                break

            all_properties.extend(records)
            offset += batch_size

            # Break if we got fewer records than requested (last page)
            if len(records) < batch_size:
                break

            # Add a small delay to avoid rate limiting
            time.sleep(0.5)

        logger.info(f"Fetched {len(all_properties)} total properties")
        return all_properties
