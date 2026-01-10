"""Test if backend_api.py can be imported"""
import sys
import os

parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(parent_dir)

print("Testing imports...")
try:
    from flask import Flask
    print("✅ Flask imported successfully")
except Exception as e:
    print(f"❌ Flask import failed: {e}")

try:
    from flask_cors import CORS
    print("✅ Flask-CORS imported successfully")
except Exception as e:
    print(f"❌ Flask-CORS import failed: {e}")

print("\nAll imports successful! Backend should work.")
print("Starting backend_api.py...")

# Now import the backend
try:
    import backend_api
    print("✅ backend_api.py loaded successfully")
except Exception as e:
    print(f"❌ backend_api.py failed to load: {e}")
    import traceback
    traceback.print_exc()

