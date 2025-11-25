import json
import requests
from app.config import Config

PORTAL_ID = Config.ZOHO_PORTAL_ID
PROJECT_ID = Config.ZOHO_PROJECT_ID

def get_token():
    url = f"{Config.ZOHO_ACCOUNTS_URL}/oauth/v2/token"
    params = {
        "refresh_token": Config.ZOHO_REFRESH_TOKEN,
        "client_id": Config.ZOHO_CLIENT_ID,
        "client_secret": Config.ZOHO_CLIENT_SECRET,
        "grant_type": "refresh_token",
    }
    return requests.post(url, params=params).json()["access_token"]

def main():
    token = get_token()

    # Get task layout details for required fields
    url = f"https://projectsapi.zoho.com/restapi/portal/{PORTAL_ID}/projects/{PROJECT_ID}/tasks/metadata/"
    headers = {
        "Authorization": f"Zoho-oauthtoken {token}"
    }

    print("\nGET Task Metadata:", url)
    resp = requests.get(url, headers=headers)
    print("Status:", resp.status_code)
    print(resp.text)

if __name__ == "__main__":
    main()
