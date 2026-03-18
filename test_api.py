import requests
import json

url = "http://localhost:5000/generate-email"
payload = {
    "recipient_name": "Audit Test",
    "recipient_email": "audit@example.com",
    "purpose": "Final System Verification",
    "tone": "Professional",
    "key_points": "The AI integration must be solid."
}

try:
    response = requests.post(url, json=payload, timeout=30)
    print(f"Status Code: {response.status_code}")
    print("Response JSON:")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Test Failed: {e}")
