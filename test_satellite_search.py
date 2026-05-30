"""
Test the new satellite search functionality
"""
import requests
import json

BASE_URL = "http://localhost:5000"

print("=" * 60)
print("SATELLITE SEARCH FEATURE TEST")
print("=" * 60)

# Test 1: Get all available satellites
print("\n1. GET /api/satellites")
print("-" * 60)
try:
    response = requests.get(f"{BASE_URL}/api/satellites")
    data = response.json()
    print(f"Status: {data['status']}")
    print(f"Current Selection: {data['current_selection']}")
    print(f"Total Available: {data['total_available']}")
    print("\nAvailable Satellites:")
    for sat in data['satellites']:
        print(f"  - {sat['id']:20} ({sat['type']:3}) Mass: {sat['mass']:7} kg RCS: {sat['rcs']}m²")
except Exception as e:
    print(f"Error: {e}")

# Test 2: Search for satellites
print("\n2. GET /api/satellites/search?q=GPS")
print("-" * 60)
try:
    response = requests.get(f"{BASE_URL}/api/satellites/search?q=GPS")
    data = response.json()
    print(f"Query: {data['query']}")
    print(f"Results Found: {data['count']}")
    for sat in data['results']:
        print(f"  - {sat['id']:20} ({sat['type']:3}) Mass: {sat['mass']} kg")
except Exception as e:
    print(f"Error: {e}")

# Test 3: Search for LEO satellites
print("\n3. GET /api/satellites/search?q=LEO")
print("-" * 60)
try:
    response = requests.get(f"{BASE_URL}/api/satellites/search?q=ISS")
    data = response.json()
    print(f"Query: {data['query']}")
    print(f"Results Found: {data['count']}")
    for sat in data['results']:
        print(f"  - {sat['id']:20} ({sat['type']:3}) Mass: {sat['mass']:7} kg RCS: {sat['rcs']}m²")
except Exception as e:
    print(f"Error: {e}")

# Test 4: Select a satellite
print("\n4. POST /api/satellites/select")
print("-" * 60)
try:
    response = requests.post(
        f"{BASE_URL}/api/satellites/select",
        json={"satellite_id": "ISS-TRACKER"},
        headers={"Content-Type": "application/json"}
    )
    data = response.json()
    print(f"Status: {data['status']}")
    print(f"Message: {data['message']}")
    print(f"Now Monitoring: {data['selected_satellite']}")
    print(f"Satellite Info: Type={data['satellite_info']['type']}, Mass={data['satellite_info']['mass']}kg")
except Exception as e:
    print(f"Error: {e}")

# Test 5: Get current selected satellite
print("\n5. GET /api/satellites/current")
print("-" * 60)
try:
    response = requests.get(f"{BASE_URL}/api/satellites/current")
    data = response.json()
    print(f"Status: {data['status']}")
    print(f"Current Satellite: {data['current_satellite']}")
    print(f"Satellite Type: {data['info']['type']}")
    print(f"Satellite Mass: {data['info']['mass']} kg")
    print(f"Satellite RCS: {data['info']['rcs']} m²")
except Exception as e:
    print(f"Error: {e}")

# Test 6: Select back to SENTINEL-X1
print("\n6. POST /api/satellites/select (SENTINEL-X1)")
print("-" * 60)
try:
    response = requests.post(
        f"{BASE_URL}/api/satellites/select",
        json={"satellite_id": "SENTINEL-X1"},
        headers={"Content-Type": "application/json"}
    )
    data = response.json()
    print(f"Status: {data['status']}")
    print(f"Now Monitoring: {data['selected_satellite']}")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 60)
print("TEST COMPLETE")
print("=" * 60)
