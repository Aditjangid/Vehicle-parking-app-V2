import requests
import time

BASE_URL = "http://localhost:5000/api"

print("Testing release endpoint...")
timestamp = int(time.time())
username = f"testuser_{timestamp}"

# Register
print("1. Registering...")
r = requests.post(f"{BASE_URL}/auth/register", json={
    "username": username,
    "email": f"{username}@example.com",
    "password": "TestPass123!"
})
print(f"   Status: {r.status_code}")

# Login
print("2. Logging in...")
r = requests.post(f"{BASE_URL}/auth/login", json={
    "username": username,
    "password": "TestPass123!"
})
print(f"   Status: {r.status_code}")
token = r.json()['access_token']
headers = {"Authorization": f"Bearer {token}"}

# Get lots
print("3. Getting parking lots...")
r = requests.get(f"{BASE_URL}/parking-lots", headers=headers)
print(f"   Status: {r.status_code}")
lot_id = r.json()[0]['id']

# Book
print("4. Booking spot...")
r = requests.post(f"{BASE_URL}/reservations", headers=headers, json={"lot_id": lot_id})
print(f"   Status: {r.status_code}")
reservation_id = r.json()['reservation']['id']

# Release
print(f"5. Releasing spot {reservation_id}...")
try:
    r = requests.put(f"{BASE_URL}/reservations/{reservation_id}/release", headers=headers, timeout=5)
    print(f"   Status: {r.status_code}")
    print(f"   Response: {r.json()}")
    print("SUCCESS!")
except requests.exceptions.Timeout:
    print("   TIMEOUT!")
except Exception as e:
    print(f"   ERROR: {e}")
