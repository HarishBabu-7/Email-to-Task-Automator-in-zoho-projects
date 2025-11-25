import requests
from app.config import Config

url = "https://projectsapi.zoho.com/restapi/portals/"
headers = {
    "Authorization": f"Zoho-oauthtoken {Config.ZOHO_REFRESH_TOKEN}"
}

print("Fetching portal IDs...")
resp = requests.get(url, headers=headers)
print(resp.status_code)
print(resp.text)
