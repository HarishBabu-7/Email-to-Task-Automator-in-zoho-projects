# test_zoho_task_post.py
import json
import traceback
import requests
from app.config import Config

PORTAL_ID = Config.ZOHO_PORTAL_ID
PROJECT_ID = Config.ZOHO_PROJECT_ID
TASKLIST_ID = Config.ZOHO_TASKLIST_ID

# Get a fresh access token using your existing config (no secrets printed)
def get_access_token():
    url = f"{Config.ZOHO_ACCOUNTS_URL}/oauth/v2/token"
    params = {
        "refresh_token": Config.ZOHO_REFRESH_TOKEN,
        "client_id": Config.ZOHO_CLIENT_ID,
        "client_secret": Config.ZOHO_CLIENT_SECRET,
        "grant_type": "refresh_token",
    }
    r = requests.post(url, params=params)
    r.raise_for_status()
    return r.json().get("access_token")

def pretty_print_resp(r):
    print("Status Code:", r.status_code)
    print("Headers:", dict(r.headers))
    # try to print JSON safely
    try:
        print("JSON Body:", json.dumps(r.json(), indent=2))
    except Exception:
        print("Text Body:", r.text)

def main():
    try:
        token = get_access_token()
    except Exception:
        print("Failed to get access token:")
        traceback.print_exc()
        return

    headers = {
        "Authorization": f"Zoho-oauthtoken {token}",
        "Content-Type": "application/json"
    }

    # 1) List tasklists for the project (confirm IDs and names)
    tl_url = f"https://projectsapi.zoho.com/restapi/portal/{PORTAL_ID}/projects/{PROJECT_ID}/tasklists/"
    print("GET tasklists ->", tl_url)
    try:
        r = requests.get(tl_url, headers=headers, timeout=30)
        pretty_print_resp(r)
    except Exception:
        print("GET tasklists failed:")
        traceback.print_exc()

    # 2) Try to create a test task (do not spam — uses minimal fields)
    create_url = f"https://projectsapi.zoho.com/restapi/portal/{PORTAL_ID}/projects/{PROJECT_ID}/tasks/"
    payload = {
        "task": {
            "name": "API Test Task from script",
            "description": "This is a test task created by test_zoho_task_post.py",
            "tasklist_id": TASKLIST_ID
        }
    }

    print("\nPOST create task ->", create_url)
    print("Payload:", json.dumps(payload, indent=2))
    try:
        r = requests.post(create_url, json=payload, headers=headers, timeout=30)
        pretty_print_resp(r)
    except Exception:
        print("POST task failed:")
        traceback.print_exc()

if __name__ == "__main__":
    main()
