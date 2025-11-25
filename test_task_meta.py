import os
import requests
from dotenv import load_dotenv

load_dotenv()

ACCESS_TOKEN = os.getenv("ZOHO_ACCESS_TOKEN")
PORTAL_ID = os.getenv("ZOHO_PORTAL_ID")
PROJECT_ID = os.getenv("ZOHO_PROJECT_ID")

url = f"https://projectsapi.zoho.com/restapi/portal/{PORTAL_ID}/projects/{PROJECT_ID}/tasks/meta/"

headers = {
    "Authorization": f"Zoho-oauthtoken {ACCESS_TOKEN}",
    "Content-Type": "application/json"
}

print("Requesting metadata:", url)
res = requests.get(url, headers=headers)

print("\nStatus:", res.status_code)
print("Body:\n", res.text)
