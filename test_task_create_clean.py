import os
import requests

ACCESS_TOKEN = os.getenv("ZOHO_ACCESS_TOKEN")
PORTAL_ID = os.getenv("ZOHO_PORTAL_ID")
PROJECT_ID = os.getenv("ZOHO_PROJECT_ID")
TASKLIST_ID = os.getenv("ZOHO_TASKLIST_ID")

url = f"https://projectsapi.zoho.com/restapi/portal/{PORTAL_ID}/projects/{PROJECT_ID}/tasks/"

payload = {
    "task": {
        "name": "Clean Test Task 1",
        "description": "Created using minimal payload",
        "tasklist_id": TASKLIST_ID
    }
}

headers = {
    "Authorization": f"Zoho-oauthtoken {ACCESS_TOKEN}"
}

resp = requests.post(url, json=payload, headers=headers)

print("Status:", resp.status_code)
print("Body:", resp.text)
