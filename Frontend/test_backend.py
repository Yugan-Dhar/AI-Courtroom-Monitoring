"""
Simple test script to verify the backend API is working
"""

import requests
import sys

def test_health_check():
    """Test the health check endpoint"""
    try:
        response = requests.get('http://localhost:5000/api/health')
        if response.status_code == 200:
            print("✅ Health check passed!")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed with status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend API")
        print("   Make sure backend_api.py is running on http://localhost:5000")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    print("=" * 60)
    print("Legal Audio Analysis Backend API Test")
    print("=" * 60)
    print()
    
    print("Testing backend API connection...")
    print()
    
    if test_health_check():
        print()
        print("✅ Backend API is running correctly!")
        print()
        print("You can now:")
        print("  1. Open index.html in your browser")
        print("  2. Upload an audio file")
        print("  3. Get real analysis results")
        print()
    else:
        print()
        print("❌ Backend API is not running")
        print()
        print("To start the backend:")
        print("  1. Open a terminal in the Frontend folder")
        print("  2. Run: python backend_api.py")
        print("  3. Wait for 'Running on http://0.0.0.0:5000'")
        print("  4. Run this test again")
        print()
        sys.exit(1)


if __name__ == '__main__':
    main()

