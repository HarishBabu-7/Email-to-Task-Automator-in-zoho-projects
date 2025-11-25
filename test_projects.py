import requests
from app.config import Config

access = input("Enter zoho access token: ")

url = f"https://projects.zoho.com/restapi/portal/{Config.ZOHO_PORTAL_ID}/projects/"

headers = {
    "Authorization": f"Zoho-oauthtoken {access}"
}

r = requests.get(url, headers=headers)
print(r.status_code)
print(r.text)
