"""
Authentication module for Dubai Land Department APIs
"""

import requests
import time
from typing import Optional, Dict
from datetime import datetime, timedelta
import logging

from .config import API_KEY, API_SECRET, AUTH_URL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DubaiAPIAuth:
    """
    Handles authentication for Dubai Land Department APIs
    """

    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
        """
        Initialize the authentication handler

        Args:
            api_key: API key for Dubai Pulse (defaults to environment variable)
            api_secret: API secret for Dubai Pulse (defaults to environment variable)
        """
        self.api_key = api_key or API_KEY
        self.api_secret = api_secret or API_SECRET
        self.access_token: Optional[str] = None
        self.token_expiry: Optional[datetime] = None

        if not self.api_key or not self.api_secret:
            logger.warning("API credentials not set. Please set DUBAI_API_KEY and DUBAI_API_SECRET environment variables.")

    def get_access_token(self, force_refresh: bool = False) -> Optional[str]:
        """
        Get a valid access token, refreshing if necessary

        Args:
            force_refresh: Force token refresh even if current token is valid

        Returns:
            Access token string or None if authentication fails
        """
        # Check if we have a valid token
        if not force_refresh and self.access_token and self.token_expiry:
            if datetime.now() < self.token_expiry:
                return self.access_token

        # Request new token
        return self._request_new_token()

    def _request_new_token(self) -> Optional[str]:
        """
        Request a new access token from the API

        Returns:
            Access token string or None if request fails
        """
        if not self.api_key or not self.api_secret:
            logger.error("Cannot request token: API credentials not set")
            return None

        try:
            logger.info("Requesting new access token...")

            headers = {
                "Content-Type": "application/json"
            }

            auth = (self.api_key, self.api_secret)

            response = requests.post(
                AUTH_URL,
                auth=auth,
                headers=headers,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()
            self.access_token = data.get("access_token")

            # Token typically expires in 3600 seconds (1 hour)
            # Set expiry to 55 minutes to be safe
            expires_in = data.get("expires_in", 3600)
            self.token_expiry = datetime.now() + timedelta(seconds=expires_in - 300)

            logger.info("Successfully obtained access token")
            return self.access_token

        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to obtain access token: {e}")
            return None

    def get_auth_headers(self) -> Dict[str, str]:
        """
        Get authorization headers for API requests

        Returns:
            Dictionary with authorization headers
        """
        token = self.get_access_token()
        if not token:
            logger.warning("No valid access token available")
            return {}

        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
