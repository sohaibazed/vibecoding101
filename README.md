# Red Hat Console Service Account Authentication

This project provides a Python client for authenticating to Red Hat Hybrid Cloud Console (console.redhat.com) using service account credentials.

## Overview

Red Hat Console APIs require OAuth2 token-based authentication using service accounts. This library handles:

- Token acquisition from Red Hat SSO
- Automatic token refresh (tokens expire after 15 minutes)
- Authenticated HTTP requests to Console APIs

## Prerequisites

1. A Red Hat service account with client ID and client secret
2. Python 3.7 or higher

## Creating a Service Account

1. Navigate to [Red Hat Console Service Accounts](https://console.redhat.com/settings/service-accounts)
2. Click "Create service account"
3. Enter a name and description
4. Save the generated **Client ID** and **Client Secret** (you won't be able to view the secret again)

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

### Option 1: Environment Variables

Create a `.env` file or export environment variables:

```bash
export REDHAT_CLIENT_ID='your-client-id'
export REDHAT_CLIENT_SECRET='your-client-secret'
```

### Option 2: Direct Credentials

Pass credentials directly when creating the client:

```python
from redhat_console_auth import create_client

client = create_client(
    client_id='your-client-id',
    client_secret='your-client-secret'
)
```

## Usage

### Basic Example

```python
from redhat_console_auth import create_client

# Create authentication client
client = create_client()

# Make authenticated requests
response = client.get('https://console.redhat.com/api/some-endpoint')
print(response.json())
```

### Advanced Usage

```python
from redhat_console_auth import RedHatConsoleAuth
import os

# Initialize client
auth = RedHatConsoleAuth(
    client_id=os.getenv('REDHAT_CLIENT_ID'),
    client_secret=os.getenv('REDHAT_CLIENT_SECRET')
)

# Get access token directly
token = auth.get_access_token()
print(f"Access Token: {token}")

# Get auth headers for custom requests
headers = auth.get_auth_headers()

# Make various authenticated requests
response = auth.get('https://console.redhat.com/api/endpoint')
response = auth.post('https://console.redhat.com/api/endpoint', json={'key': 'value'})
response = auth.put('https://console.redhat.com/api/endpoint/123', json={'key': 'value'})
response = auth.delete('https://console.redhat.com/api/endpoint/123')
```

### Using with Red Hat Insights API

```python
from redhat_console_auth import create_client

client = create_client()

# Example: Get systems from Insights Inventory
response = client.get('https://console.redhat.com/api/inventory/v1/hosts')
hosts = response.json()

print(f"Total hosts: {hosts['total']}")
for host in hosts['results']:
    print(f"  - {host['display_name']}")
```

### Token Management

The client automatically handles token lifecycle:

- Tokens are cached and reused
- Automatic refresh before expiration (15-minute token lifetime)
- Tokens refresh 10 minutes before expiry to ensure continuous access

```python
# Force token refresh
token = auth.get_access_token(force_refresh=True)

# Check if token is valid
is_valid = auth._is_token_valid()
```

## Running the Example

```bash
# Set credentials
export REDHAT_CLIENT_ID='your-client-id'
export REDHAT_CLIENT_SECRET='your-client-secret'

# Run the example
python redhat_console_auth.py
```

## API Reference

### `RedHatConsoleAuth`

Main authentication client class.

#### Methods

- `__init__(client_id, client_secret)` - Initialize with service account credentials
- `get_access_token(force_refresh=False)` - Get valid access token
- `get_auth_headers()` - Get dict with Authorization header
- `get(url, **kwargs)` - Make authenticated GET request
- `post(url, **kwargs)` - Make authenticated POST request
- `put(url, **kwargs)` - Make authenticated PUT request
- `delete(url, **kwargs)` - Make authenticated DELETE request
- `make_authenticated_request(method, url, **kwargs)` - Make any authenticated request

### `create_client(client_id, client_secret)`

Factory function to create a RedHatConsoleAuth instance.

## Authentication Flow

1. Client sends credentials (client_id + client_secret) to Red Hat SSO
2. SSO returns access token (valid for 15 minutes)
3. Access token is used in Authorization header: `Bearer <token>`
4. Token automatically refreshes 10 minutes before expiry
5. All API requests use the current valid token

## Error Handling

```python
from redhat_console_auth import create_client
import requests

try:
    client = create_client()
    response = client.get('https://console.redhat.com/api/endpoint')
    data = response.json()
except ValueError as e:
    print(f"Configuration error: {e}")
except requests.exceptions.HTTPError as e:
    print(f"HTTP error: {e}")
except requests.exceptions.RequestException as e:
    print(f"Request failed: {e}")
```

## Security Best Practices

1. Never commit credentials to version control
2. Use environment variables or secure secret management
3. Rotate service account credentials regularly
4. Limit service account permissions to required scopes
5. Monitor service account usage in Red Hat Console

## Resources

- [Red Hat Hybrid Cloud Console](https://console.redhat.com)
- [Service Account Management](https://console.redhat.com/settings/service-accounts)
- [Red Hat API Documentation](https://access.redhat.com/articles/7036194)

## License

This project is provided as-is for connecting to Red Hat Console services.
