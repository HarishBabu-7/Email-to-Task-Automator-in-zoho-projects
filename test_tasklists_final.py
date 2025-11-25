import os
import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("ZOHO_ACCESS_TOKEN")
PORTAL = os.getenv("ZOHO_PORTAL_ID")
PROJECT = os.getenv("ZOHO_PROJECT_ID")

url = f"https://projects.zoho.com/restapi/portal/{PORTAL}/projects/{PROJECT}/tasklists/"

headers = {
    "Authorization": f"Zoho-oauthtoken {TOKEN}"
}

print("Requesting tasklists:", url)
res = requests.get(url, headers=headers)

print("\nSTATUS:", res.status_code)
print("BODY:\n", res.text)
