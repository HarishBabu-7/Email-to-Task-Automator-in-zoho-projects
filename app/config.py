import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Ensure data directory exists
DATA_DIR = Path('data')
DATA_DIR.mkdir(exist_ok=True)

class Config:
    # File paths
    LAST_UID_FILE = str(DATA_DIR / '.last_uid')
    PROCESSED_TASKS_FILE = str(DATA_DIR / '.processed_tasks.json')

    # ===============================
    # IMAP / Gmail Settings
    # ===============================
    IMAP_HOST = os.getenv("IMAP_HOST", "imap.gmail.com")
    IMAP_PORT = int(os.getenv("IMAP_PORT", 993))

    EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

    IMAP_USER = EMAIL_ADDRESS
    IMAP_PASS = EMAIL_PASSWORD
    IMAP_MAILBOX = os.getenv("IMAP_MAILBOX", "INBOX")

    # ===============================
    # General App Settings
    # ===============================
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-key-change-in-production')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    POLL_INTERVAL = int(os.getenv('POLL_INTERVAL', '30'))

    # ===============================
    # Zoho Projects OAuth Settings
    # ===============================
    ZOHO_CLIENT_ID = os.getenv("ZOHO_CLIENT_ID")
    ZOHO_CLIENT_SECRET = os.getenv("ZOHO_CLIENT_SECRET")
    ZOHO_REFRESH_TOKEN = os.getenv("ZOHO_REFRESH_TOKEN")

    # Zoho US region domains
    ZOHO_ACCOUNTS_URL = "https://accounts.zoho.com"
    ZOHO_PROJECTS_API = "https://projectsapi.zoho.com"

    # IDs for posting tasks
    ZOHO_PORTAL_ID = os.getenv("ZOHO_PORTAL_ID")
    ZOHO_PROJECT_ID = os.getenv("ZOHO_PROJECT_ID")
    ZOHO_TASKLIST_ID = os.getenv("ZOHO_TASKLIST_ID")

    # ===============================
    # OpenAI
    # ===============================
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

    MAX_TASK_NAME_LENGTH = 80
    MAX_RETRIES = 3

    @classmethod
    def validate(cls):
        required_vars = [
            'EMAIL_ADDRESS', 'EMAIL_PASSWORD',
            'ZOHO_CLIENT_ID', 'ZOHO_CLIENT_SECRET',
            'ZOHO_REFRESH_TOKEN', 'ZOHO_PORTAL_ID',
            'ZOHO_PROJECT_ID', 'ZOHO_TASKLIST_ID',
            'OPENAI_API_KEY'
        ]
        missing = [v for v in required_vars if not getattr(cls, v)]
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")


# Validate now
Config.validate()
