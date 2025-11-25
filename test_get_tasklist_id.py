import os
import requests
from dotenv import load_dotenv

load_dotenv()

ACCESS_TOKEN = os.getenv("ZOHO_ACCESS_TOKEN")
PORTAL_ID = os.getenv("ZOHO_PORTAL_ID")
PROJECT_ID = os.getenv("ZOHO_PROJECT_ID")

# USE THE REAL TASK ID YOU OPENED IN BROWSER
TASK_ID = "2605027000000070020"   # <-- YOUR TASK ID


def get_task_details():
    url = (
        f"https://projectsapi.zoho.com/restapi/portal/{PORTAL_ID}"
        f"/projects/{PROJECT_ID}/tasks/{TASK_ID}/"
    )

    print("Requesting:", url)

    headers = {
        "Authorization": f"Zoho-oauthtoken {ACCESS_TOKEN}",
    }

    res = requests.get(url, headers=headers)

    print("\nSTATUS:", res.status_code)
    print("BODY:\n", res.text)


if __name__ == "__main__":
    get_task_details()
