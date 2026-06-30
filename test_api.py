import requests
import sys

def test():
    try:
        # Login
        print("Logging in...")
        res = requests.post('http://localhost:8000/api/auth/login', data={'username': 'admin@test.com', 'password': 'password123'})
        if res.status_code != 200:
            print("Login failed:", res.status_code, res.text)
            return
            
        token = res.json()['access_token']
        print("Got token.")
        
        # Dashboard
        print("Fetching dashboard...")
        res2 = requests.get('http://localhost:8000/api/admin/dashboard', headers={'Authorization': 'Bearer ' + token})
        print('Dashboard Status:', res2.status_code)
        if res2.status_code != 200:
            print('Dashboard Error:', res2.text)
        else:
            print('Dashboard Success!')
            
    except Exception as e:
        print("Exception:", e)

if __name__ == '__main__':
    test()
