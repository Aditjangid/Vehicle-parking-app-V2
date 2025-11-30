import requests
import json

BASE_URL = 'http://localhost:5000/api'

def seed_data():
    # Login as admin
    auth_res = requests.post(f'{BASE_URL}/auth/login', json={
        'username': 'admin',
        'password': 'admin123'
    })
    
    if auth_res.status_code != 200:
        print("Admin login failed")
        return
        
    token = auth_res.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    # Create Parking Lot
    lot_data = {
        'name': 'Downtown Parking',
        'prime_location_name': 'City Center',
        'address': '123 Main St',
        'pin_code': '10001',
        'price_per_hour': 10.0,
        'number_of_spots': 5
    }
    
    res = requests.post(f'{BASE_URL}/parking-lots', json=lot_data, headers=headers)
    
    if res.status_code == 201:
        print("Parking lot created successfully")
    else:
        print(f"Failed to create parking lot: {res.text}")

if __name__ == '__main__':
    seed_data()
