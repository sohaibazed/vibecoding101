#!/usr/bin/env python3
"""
Red Hat Console Service Account Authentication

This module provides authentication functionality for console.redhat.com
using service account credentials (client_id and client_secret).
"""

import os
import time
import requests
from typing import Optional, Dict
from datetime import datetime, timedelta


class RedHatConsoleAuth:
    """
    Handles authentication to Red Hat Console (console.redhat.com) using service accounts.

    The authentication uses OAuth2 client credentials flow through Red Hat SSO.
    Tokens expire after 15 minutes (900 seconds) and should be rotated every 10 minutes.
    """

    SSO_TOKEN_URL = "https://sso.redhat.com/auth/realms/redhat-external/protocol/openid-connect/token"
    TOKEN_EXPIRY_BUFFER = 600  # Refresh token 10 minutes (600 seconds) before expiry

    def __init__(self, client_id: Optional[str] = None, client_secret: Optional[str] = None):
        """
        Initialize the Red Hat Console authentication client.

        Args:
            client_id: Service account client ID. If not provided, reads from
                      REDHAT_CLIENT_ID environment variable.
            client_secret: Service account client secret. If not provided, reads from
                          REDHAT_CLIENT_SECRET environment variable.

        Raises:
            ValueError: If credentials are not provided and not found in environment.
        """
        self.client_id = client_id or os.getenv('REDHAT_CLIENT_ID')
        self.client_secret = client_secret or os.getenv('REDHAT_CLIENT_SECRET')

        if not self.client_id or not self.client_secret:
            raise ValueError(
                "Service account credentials not provided. "
                "Please provide client_id and client_secret, or set "
                "REDHAT_CLIENT_ID and REDHAT_CLIENT_SECRET environment variables."
            )

        self._access_token: Optional[str] = None
        self._token_expires_at: Optional[datetime] = None
        self._refresh_token: Optional[str] = None

    def get_access_token(self, force_refresh: bool = False) -> str:
        """
        Get a valid access token, refreshing if necessary.

        Args:
            force_refresh: If True, force token refresh even if current token is valid.

        Returns:
            A valid access token string.

        Raises:
            requests.exceptions.RequestException: If token request fails.
        """
        if force_refresh or not self._is_token_valid():
            self._refresh_access_token()

        return self._access_token

    def _is_token_valid(self) -> bool:
        """
        Check if the current access token is valid and not near expiry.

        Returns:
            True if token exists and is not expired or near expiry, False otherwise.
        """
        if not self._access_token or not self._token_expires_at:
            return False

        # Check if token will expire within the buffer time
        time_until_expiry = (self._token_expires_at - datetime.now()).total_seconds()
        return time_until_expiry > self.TOKEN_EXPIRY_BUFFER

    def _refresh_access_token(self) -> None:
        """
        Request a new access token from Red Hat SSO.

        Raises:
            requests.exceptions.RequestException: If token request fails.
        """
        payload = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
        }

        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
        }

        response = requests.post(
            self.SSO_TOKEN_URL,
            data=payload,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        token_data = response.json()
        self._access_token = token_data['access_token']

        # Token typically expires in 900 seconds (15 minutes)
        expires_in = token_data.get('expires_in', 900)
        self._token_expires_at = datetime.now() + timedelta(seconds=expires_in)

        # Store refresh token if provided
        self._refresh_token = token_data.get('refresh_token')

    def get_auth_headers(self) -> Dict[str, str]:
        """
        Get HTTP headers with valid authentication.

        Returns:
            Dictionary containing Authorization header with Bearer token.
        """
        token = self.get_access_token()
        return {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json',
        }

    def make_authenticated_request(
        self,
        method: str,
        url: str,
        **kwargs
    ) -> requests.Response:
        """
        Make an authenticated HTTP request to Red Hat Console APIs.

        Args:
            method: HTTP method (GET, POST, PUT, DELETE, etc.)
            url: Full URL to request
            **kwargs: Additional arguments to pass to requests.request()

        Returns:
            requests.Response object

        Raises:
            requests.exceptions.RequestException: If request fails.
        """
        headers = kwargs.pop('headers', {})
        headers.update(self.get_auth_headers())

        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            **kwargs
        )

        response.raise_for_status()
        return response

    def get(self, url: str, **kwargs) -> requests.Response:
        """Make an authenticated GET request."""
        return self.make_authenticated_request('GET', url, **kwargs)

    def post(self, url: str, **kwargs) -> requests.Response:
        """Make an authenticated POST request."""
        return self.make_authenticated_request('POST', url, **kwargs)

    def put(self, url: str, **kwargs) -> requests.Response:
        """Make an authenticated PUT request."""
        return self.make_authenticated_request('PUT', url, **kwargs)

    def delete(self, url: str, **kwargs) -> requests.Response:
        """Make an authenticated DELETE request."""
        return self.make_authenticated_request('DELETE', url, **kwargs)

    def get_running_clusters(self, limit: int = 10) -> Dict:
        """
        Fetch running OpenShift clusters from Red Hat Cluster Manager.

        Args:
            limit: Maximum number of clusters to return (default: 10)

        Returns:
            Dictionary containing cluster information with the following structure:
            {
                'kind': 'ClusterList',
                'page': 1,
                'size': <number of clusters returned>,
                'total': <total number of running clusters>,
                'items': [<list of cluster objects>]
            }

        Raises:
            requests.exceptions.RequestException: If API request fails.

        Example:
            >>> auth_client = create_client()
            >>> clusters = auth_client.get_running_clusters(limit=10)
            >>> for cluster in clusters['items']:
            ...     print(f"Cluster: {cluster['name']} - State: {cluster['state']}")
        """
        # OpenShift Cluster Manager API endpoint
        url = "https://api.openshift.com/api/clusters_mgmt/v1/clusters"

        # Query parameters to filter for running clusters and limit results
        params = {
            'size': limit,
            'search': "state='ready'"  # Filter for running/ready clusters
        }

        try:
            response = self.get(url, params=params, timeout=30)
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching clusters: {e}")
            raise


def create_client(client_id: Optional[str] = None, client_secret: Optional[str] = None) -> RedHatConsoleAuth:
    """
    Factory function to create a Red Hat Console authentication client.

    Args:
        client_id: Service account client ID
        client_secret: Service account client secret

    Returns:
        Configured RedHatConsoleAuth instance
    """
    return RedHatConsoleAuth(client_id=client_id, client_secret=client_secret)


if __name__ == '__main__':
    # Example usage
    import json

    print("Red Hat Console Service Account Authentication Example")
    print("=" * 60)

    try:
        # Create authentication client (will read from environment variables)
        auth_client = create_client()

        print("✓ Authentication client created")

        # Get access token
        token = auth_client.get_access_token()
        print(f"✓ Access token obtained (length: {len(token)})")

        # Example: Make a request to Red Hat Console API
        # Uncomment and modify the URL below for your specific API endpoint
        # response = auth_client.get('https://console.redhat.com/api/[your-endpoint]')
        # print(f"✓ API request successful: {response.status_code}")
        # print(json.dumps(response.json(), indent=2))

        print("\nAuthentication successful!")
        print("\nTo use this in your code:")
        print("  from redhat_console_auth import create_client")
        print("  client = create_client()")
        print("  response = client.get('https://console.redhat.com/api/[endpoint]')")

    except ValueError as e:
        print(f"\n✗ Configuration error: {e}")
        print("\nPlease set environment variables:")
        print("  export REDHAT_CLIENT_ID='your-client-id'")
        print("  export REDHAT_CLIENT_SECRET='your-client-secret'")
    except requests.exceptions.RequestException as e:
        print(f"\n✗ Authentication failed: {e}")
