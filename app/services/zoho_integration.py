import logging
import requests
from app.config import Config
import re

LOG = logging.getLogger("app.services.zoho_integration")


class ZohoAPI:
    def __init__(self):
        self.client_id = Config.ZOHO_CLIENT_ID
        self.client_secret = Config.ZOHO_CLIENT_SECRET
        self.refresh_token = Config.ZOHO_REFRESH_TOKEN
        self.portal_id = Config.ZOHO_PORTAL_ID
        self.project_id = Config.ZOHO_PROJECT_ID
        self.tasklist_id = Config.ZOHO_TASKLIST_ID
        self.accounts_url = Config.ZOHO_ACCOUNTS_URL
        self.base_api = "https://projectsapi.zoho.com"

        self.access_token = None
        self.get_access_token()

    def get_access_token(self):
        url = f"{self.accounts_url}/oauth/v2/token"

        params = {
            "refresh_token": self.refresh_token,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "grant_type": "refresh_token",
        }

        try:
            resp = requests.post(url, params=params)
            resp.raise_for_status()
            self.access_token = resp.json().get("access_token")

            LOG.info("Zoho access token refreshed")
        except Exception as e:
            LOG.error("Failed to refresh Zoho access token")
            LOG.error(str(e))

    def create_task(self, task_data):
        if not self.access_token:
            self.get_access_token()

        clean_name = re.sub("<.*?>", "", task_data.get("name", "")).strip().replace("\xa0", " ")
        clean_desc = re.sub("<.*?>", "", task_data.get("description", "")).strip().replace("\xa0", " ")

        if len(clean_name) > 100:
            clean_name = clean_name[:100]

        if not clean_name:
            clean_name = "Task"

        url = (
            f"https://projectsapi.zoho.com/restapi/portal/"
            f"{self.portal_id}/projects/{self.project_id}/tasks/"
        )

        # IMPORTANT: FORM FIELDS, NOT JSON
        payload = {
            "name": clean_name,
            "description": clean_desc,
            "tasklist_id": self.tasklist_id
        }

        headers = {
            "Authorization": f"Zoho-oauthtoken {self.access_token}"
        }

        try:
            resp = requests.post(url, data=payload, headers=headers)
            LOG.error(f"Zoho API RESPONSE: {resp.text}")

            resp.raise_for_status()
            LOG.info(f"Task created successfully: {clean_name}")
            return resp.json()

        except Exception as e:
            LOG.error(f"Error creating Zoho task: {clean_name}")
            LOG.error(f"Payload sent: {payload}")
            LOG.error(f"Response: {resp.text}")
            LOG.error(str(e))
            return None
