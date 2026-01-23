#!/usr/bin/env python3
"""
Load test data into the statistics dashboard

Reads sample_data.json and posts it to the backend API
"""

import json
import sys
from pathlib import Path

try:
    import httpx
except ImportError:
    print("Error: httpx not installed. Run: pip install httpx")
    sys.exit(1)


def load_test_data():
    """Load test data from sample_data.json and post to API"""
    
    # Read sample data
    sample_file = Path(__file__).parent / "sample_data.json"
    
    if not sample_file.exists():
        print(f"Error: {sample_file} not found")
        sys.exit(1)
    
    print(f"Reading test data from {sample_file}...")
    with open(sample_file) as f:
        data = json.load(f)
    
    statistics = data.get("statistics", [])
    print(f"Found {len(statistics)} statistics to load")
    
    # Post to API
    api_url = "http://localhost:8000/api/stats/ingest"
    
    print(f"\nPosting data to {api_url}...")
    
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                api_url,
                json={"statistics": statistics}
            )
            response.raise_for_status()
            
            result = response.json()
            print(f"\n✓ Success!")
            print(f"  - Ingested: {result['ingested_count']}")
            print(f"  - Failed: {result['failed_count']}")
            print(f"  - Message: {result['message']}")
            
            return True
            
    except httpx.ConnectError:
        print(f"\n✗ Error: Could not connect to {api_url}")
        print("  Make sure the backend is running (./start.sh)")
        return False
        
    except httpx.HTTPStatusError as e:
        print(f"\n✗ HTTP Error: {e.response.status_code}")
        print(f"  Response: {e.response.text}")
        return False
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False


if __name__ == "__main__":
    print("=== Statistics Dashboard - Load Test Data ===\n")
    success = load_test_data()
    sys.exit(0 if success else 1)
