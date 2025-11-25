import requests
from app.services.zoho_integration import ZohoAPI
from app.config import Config

url = f"https://projectsapi.zoho.com/restapi/portal/{Config.ZOHO_PORTAL_ID}/projects/{Config.ZOHO_PROJECT_ID}/taskcustomfields/"

headers = {
    "Authorization": f"Zoho-oauthtoken {ZohoAPI._get_access_token()}",
}

response = requests.get(url, headers=headers)

print("\n==== CUSTOM FIELDS RESPONSE ====")
print(response.text)
print("===============================\n")
