import requests
from app.config import Config

def get_access_token():
    url = f"{Config.ZOHO_ACCOUNTS_URL}/oauth/v2/token"
    params = {
        "refresh_token": Config.ZOHO_REFRESH_TOKEN,
        "client_id": Config.ZOHO_CLIENT_ID,
        "client_secret": Config.ZOHO_CLIENT_SECRET,
        "grant_type": "refresh_token",
    }
    print("Refreshing access token...")
    r = requests.post(url, params=params)
    print("Status:", r.status_code)
    print("Body:", r.text)
    r.raise_for_status()
    return r.json()["access_token"]

def main():
    access = get_access_token()

    print("\nFetching portals using access token...")
    url = "https://projectsapi.zoho.com/restapi/portals/"
    headers = {
        "Authorization": f"Zoho-oauthtoken {access}"
    }

    r = requests.get(url, headers=headers)
    print("\nPortal API Status:", r.status_code)
    print("Response:")
    print(r.text)

if __name__ == "__main__":
    main()
