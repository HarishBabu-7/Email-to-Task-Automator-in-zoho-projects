import os
import requests
from dotenv import load_dotenv

load_dotenv()

ACCESS_TOKEN = os.getenv("ZOHO_ACCESS_TOKEN")
PORTAL_ID = os.getenv("ZOHO_PORTAL_ID")
PROJECT_ID = os.getenv("ZOHO_PROJECT_ID")

url = f"https://projects.zoho.com/restapi/portal/{PORTAL_ID}/projects/{PROJECT_ID}/tasks/"

headers = {
    "Authorization": f"Zoho-oauthtoken {ACCESS_TOKEN}",
    "Content-Type": "application/json"
}

payload = {
    "task": {
        "name": "Test Task",
        "description": "Testing task creation",
        "priority": "High"
    }
}

print("Calling:", url)
res = requests.post(url, json=payload, headers=headers)

print("\nSTATUS:", res.status_code)
print("RESPONSE:\n", res.text)
