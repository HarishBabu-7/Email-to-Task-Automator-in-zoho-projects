import os
import sys
import logging
from flask import Flask, jsonify
from dotenv import load_dotenv

sys.stdout.reconfigure(encoding='utf-8')

from app import create_app
from app.services.email_service import EmailService
from app.config import Config

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)

app = create_app()

# ⭐️ Correct EmailService initialization
email_service = EmailService(
    imap_host=Config.IMAP_HOST,
    imap_user=Config.IMAP_USER,
    imap_pass=Config.IMAP_PASS,
    imap_port=Config.IMAP_PORT,
    mailbox=Config.IMAP_MAILBOX
)

@app.route('/')
def index():
    return "Email to Task Automator is running. Use /health to check status."

@app.route('/health')
def health():
    return jsonify({
        'status': 'ok',
        'service': 'email-to-task-automator'
    })

if __name__ == '__main__':
    try:
        email_service.start_polling()
        port = int(os.environ.get('PORT', 5000))
        app.run(host='0.0.0.0', port=port, debug=False)

    except KeyboardInterrupt:
        print("\nShutting down...")

    except Exception as e:
        print(f"Error: {str(e)}")
