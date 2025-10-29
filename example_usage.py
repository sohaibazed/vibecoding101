#!/usr/bin/env python3
"""
Example usage of Red Hat Console authentication client
"""

import os
import json
from redhat_console_auth import create_client


def example_basic_usage():
    """Basic authentication example"""
    print("\n" + "=" * 70)
    print("Example 1: Basic Authentication")
    print("=" * 70)

    # Create client (reads from environment variables)
    client = create_client()

    # Get access token
    token = client.get_access_token()
    print(f"✓ Access token obtained")
    print(f"  Token preview: {token[:20]}...{token[-20:]}")
    print(f"  Token length: {len(token)} characters")


def example_with_credentials():
    """Example with explicit credentials"""
    print("\n" + "=" * 70)
    print("Example 2: Authentication with Explicit Credentials")
    print("=" * 70)

    client_id = os.getenv('REDHAT_CLIENT_ID')
    client_secret = os.getenv('REDHAT_CLIENT_SECRET')

    client = create_client(
        client_id=client_id,
        client_secret=client_secret
    )

    headers = client.get_auth_headers()
    print(f"✓ Authentication headers prepared:")
    print(f"  Authorization: Bearer <token>")
    print(f"  Content-Type: {headers['Content-Type']}")


def example_api_request():
    """Example making an API request"""
    print("\n" + "=" * 70)
    print("Example 3: Making Authenticated API Requests")
    print("=" * 70)

    client = create_client()

    # Example endpoints (uncomment to use with real APIs):

    # 1. Red Hat Insights Inventory API
    # response = client.get('https://console.redhat.com/api/inventory/v1/hosts')
    # hosts = response.json()
    # print(f"Total hosts in inventory: {hosts['total']}")

    # 2. Red Hat Subscription Watch API
    # response = client.get('https://console.redhat.com/api/rhsm-subscriptions/v1/capacity/products')
    # products = response.json()
    # print(f"Products: {json.dumps(products, indent=2)}")

    # 3. Red Hat Advisor API
    # response = client.get('https://console.redhat.com/api/insights/v1/system_types')
    # system_types = response.json()
    # print(f"System types: {json.dumps(system_types, indent=2)}")

    print("Note: Uncomment the API calls above to test with real endpoints")
    print("✓ Client is ready to make authenticated requests")


def example_token_refresh():
    """Example demonstrating token refresh"""
    print("\n" + "=" * 70)
    print("Example 4: Token Refresh Handling")
    print("=" * 70)

    from redhat_console_auth import RedHatConsoleAuth

    auth = RedHatConsoleAuth(
        client_id=os.getenv('REDHAT_CLIENT_ID'),
        client_secret=os.getenv('REDHAT_CLIENT_SECRET')
    )

    # Get initial token
    token1 = auth.get_access_token()
    print(f"✓ Initial token obtained: {token1[:30]}...")

    # Get token again (should return cached token)
    token2 = auth.get_access_token()
    print(f"✓ Token retrieved from cache: {token2[:30]}...")
    print(f"  Tokens match: {token1 == token2}")

    # Force refresh
    token3 = auth.get_access_token(force_refresh=True)
    print(f"✓ New token after forced refresh: {token3[:30]}...")
    print(f"  Token changed: {token1 != token3}")


def example_error_handling():
    """Example with error handling"""
    print("\n" + "=" * 70)
    print("Example 5: Error Handling")
    print("=" * 70)

    import requests

    try:
        # This will fail if credentials are not set
        client = create_client()
        print("✓ Client created successfully")

        # Example of handling HTTP errors
        try:
            # This would fail with 404 if endpoint doesn't exist
            # response = client.get('https://console.redhat.com/api/nonexistent')
            print("✓ Error handling is in place for HTTP requests")
        except requests.exceptions.HTTPError as e:
            print(f"✗ HTTP Error: {e.response.status_code} - {e}")
        except requests.exceptions.RequestException as e:
            print(f"✗ Request Error: {e}")

    except ValueError as e:
        print(f"✗ Configuration Error: {e}")
        print("\nPlease set your credentials:")
        print("  export REDHAT_CLIENT_ID='your-client-id'")
        print("  export REDHAT_CLIENT_SECRET='your-client-secret'")


def example_custom_requests():
    """Example with custom request parameters"""
    print("\n" + "=" * 70)
    print("Example 6: Custom Request Parameters")
    print("=" * 70)

    client = create_client()

    # Example: GET with query parameters
    # response = client.get(
    #     'https://console.redhat.com/api/inventory/v1/hosts',
    #     params={'per_page': 10, 'page': 1}
    # )

    # Example: POST with JSON body
    # response = client.post(
    #     'https://console.redhat.com/api/some-endpoint',
    #     json={'name': 'example', 'value': 123}
    # )

    # Example: Custom headers
    # response = client.get(
    #     'https://console.redhat.com/api/endpoint',
    #     headers={'X-Custom-Header': 'value'}
    # )

    # Example: Timeout
    # response = client.get(
    #     'https://console.redhat.com/api/endpoint',
    #     timeout=60
    # )

    print("✓ Client supports custom request parameters:")
    print("  - Query parameters (params)")
    print("  - JSON body (json)")
    print("  - Custom headers (headers)")
    print("  - Timeouts (timeout)")
    print("  - All standard requests library options")


def example_fetch_clusters():
    """Example fetching running OpenShift clusters"""
    print("\n" + "=" * 70)
    print("Example 7: Fetch Running OpenShift Clusters")
    print("=" * 70)

    import requests

    client = create_client()

    try:
        print("Fetching first 10 running clusters from OpenShift Cluster Manager...")
        clusters = client.get_running_clusters(limit=10)

        print(f"\n✓ Successfully retrieved cluster information")
        print(f"  Total running clusters: {clusters.get('total', 0)}")
        print(f"  Clusters returned: {clusters.get('size', 0)}")

        if clusters.get('items'):
            print(f"\nCluster Details:")
            print("-" * 70)
            for idx, cluster in enumerate(clusters['items'], 1):
                print(f"\n{idx}. {cluster.get('name', 'N/A')}")
                print(f"   ID: {cluster.get('id', 'N/A')}")
                print(f"   State: {cluster.get('state', 'N/A')}")
                print(f"   Region: {cluster.get('region', {}).get('id', 'N/A')}")
                print(f"   Version: {cluster.get('version', {}).get('raw_id', 'N/A')}")
                print(f"   Created: {cluster.get('creation_timestamp', 'N/A')}")
        else:
            print("\nNo running clusters found.")

        # Show raw JSON structure (first cluster only)
        if clusters.get('items'):
            print("\n" + "-" * 70)
            print("Sample cluster data (first cluster):")
            print("-" * 70)
            print(json.dumps(clusters['items'][0], indent=2))

    except requests.exceptions.HTTPError as e:
        print(f"✗ HTTP Error: {e.response.status_code}")
        if e.response.status_code == 401:
            print("  Authentication failed. Please check your credentials.")
        elif e.response.status_code == 403:
            print("  Access forbidden. Your service account may not have cluster access.")
        else:
            print(f"  Error details: {e}")
    except requests.exceptions.RequestException as e:
        print(f"✗ Request Error: {e}")
    except Exception as e:
        print(f"✗ Error: {e}")


def main():
    """Run all examples"""
    print("\n" + "=" * 70)
    print("Red Hat Console Service Account Authentication - Examples")
    print("=" * 70)

    try:
        example_basic_usage()
        example_with_credentials()
        example_api_request()
        example_token_refresh()
        example_error_handling()
        example_custom_requests()
        example_fetch_clusters()

        print("\n" + "=" * 70)
        print("All examples completed!")
        print("=" * 70)
        print("\nNext steps:")
        print("1. Set your service account credentials in environment variables")
        print("2. Uncomment API calls in example_api_request() to test real endpoints")
        print("3. Integrate the client into your application")
        print("\nFor more information, see README.md")

    except Exception as e:
        print(f"\n✗ Error running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
