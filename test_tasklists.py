import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("ZOHO_ACCESS_TOKEN")
portal = os.getenv("ZOHO_PORTAL_ID")
project = os.getenv("ZOHO_PROJECT_ID")

url = f"https://projects.zoho.com/restapi/portal/{portal}/projects/{project}/tasklists/"

print("Requesting tasklists:", url)

res = requests.get(url, headers={
    "Authorization": f"Zoho-oauthtoken {token}"
})

print("\nStatus:", res.status_code)
print("Body:\n", res.text)
