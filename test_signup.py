import requests
import time

try:
    print("Testing signup...")
    res = requests.post("http://127.0.0.1:8000/api/auth/signup", json={
        "name": "tester",
        "email": f"test{int(time.time())}@test.com",
        "password": "password123"
    }, timeout=5)
    print("Status code:", res.status_code)
    print("Response:", res.text)
except Exception as e:
    print("Error:", e)
