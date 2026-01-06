#!/usr/bin/env python
"""
Simple Flask Connection Test
"""

import requests
import sys
import time

def test_flask_connection():
    """Test connection to Flask API"""
    
    print("🧪 Testing Flask API Connection...")
    print("=" * 60)
    
    flask_url = "http://localhost:5000"
    
    try:
        print(f"\n📡 Connecting to {flask_url}...")
        
        # Test health endpoint
        response = requests.get(f"{flask_url}/health", timeout=5)
        
        if response.status_code == 200:
            print("✅ Connection successful!")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"❌ Unexpected status code: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ Connection failed!")
        print(f"   Flask is not running on {flask_url}")
        print(f"\n💡 Please start Flask first:")
        print(f"   cd d:\\NextJSPrismaPython\\worker")
        print(f"   .\\venv\\Scripts\\python.exe app.py")
        return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_flask_connection()
    sys.exit(0 if success else 1)
