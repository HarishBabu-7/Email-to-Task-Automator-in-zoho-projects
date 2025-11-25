import requests
from dotenv import load_dotenv
import os
import sys

load_dotenv()

CLIENT_ID = os.getenv("ZOHO_CLIENT_ID")
CLIENT_SECRET = os.getenv("ZOHO_CLIENT_SECRET")
REFRESH_TOKEN = os.getenv("ZOHO_REFRESH_TOKEN")
PORTAL_ID = os.getenv("ZOHO_PORTAL_ID")
PROJECT_ID = os.getenv("ZOHO_PROJECT_ID")
ACCOUNTS_URL = os.getenv("ZOHO_ACCOUNTS_URL", "https://accounts.zoho.com")

def get_access_token():
    url = f"{ACCOUNTS_URL}/oauth/v2/token"
    params = {
        "refresh_token": REFRESH_TOKEN,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "refresh_token"
    }

    resp = requests.post(url, params=params)
    try:
        resp.raise_for_status()
        token = resp.json()["access_token"]
        print("\n✔ Access token fetched successfully")
        return token
    except:
        print("\n❌ Failed to fetch access token:")
        print(resp.text)
        sys.exit(1)


def get_tasklists(access_token):
    url = (
        f"https://projects.zoho.com/restapi/portal/"
        f"{PORTAL_ID}/projects/{PROJECT_ID}/tasklists/"
    )

    resp = requests.get(url, headers={
        "Authorization": f"Zoho-oauthtoken {access_token}"
    })

    print("\n--- Zoho Response ---")
    print(resp.status_code)
    print(resp.text)

    try:
        resp.raise_for_status()
        data = resp.json()
        tasklists = data.get("tasklists", [])
        return tasklists
    except:
        print("\n❌ Could not fetch tasklists")
        sys.exit(1)


if __name__ == "__main__":
    print("\n🔍 Auto-Detecting Zoho Tasklist ID...")
    token = get_access_token()
    lists = get_tasklists(token)

    if not lists:
        print("\n❌ No tasklists found for this project!")
    else:
        print("\n✅ Tasklists found:\n")
        for t in lists:
            print(f"Name: {t.get('name')}")
            print(f"ID:   {t.get('id')}")
            print("--------------------")

        print("\n👉 Use the above ID as your ZOHO_TASKLIST_ID")
