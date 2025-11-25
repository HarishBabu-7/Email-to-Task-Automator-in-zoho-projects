# app/services/email_service.py

import imaplib
import email
import os
import time
import json
import tempfile
import logging
from typing import List, Dict
from datetime import datetime

from ..utils.file_processor import extract_text_from_attachment
from .zoho_integration import ZohoAPI

LOG = logging.getLogger("app.services.email_service")


class EmailService:
    def __init__(self, imap_host, imap_user, imap_pass, imap_port=993, mailbox="INBOX"):
        self.imap_host = imap_host
        self.imap_user = imap_user
        self.imap_pass = imap_pass
        self.imap_port = imap_port
        self.mailbox = mailbox

        # File paths for stored data
        self.last_uid_file = "data/.last_uid"
        self.processed_tasks_file = "data/.processed_tasks.json"

        # Ensure data folder exists
        os.makedirs("data", exist_ok=True)

        self.zoho = ZohoAPI()
        self.last_uid = self._load_last_uid()
        self.processed_tasks = self._load_processed_tasks()

    # ---------------------------
    # INTERNAL STATE MANAGEMENT
    # ---------------------------

    def _load_last_uid(self) -> int:
        try:
            if os.path.exists(self.last_uid_file):
                return int(open(self.last_uid_file).read().strip())
        except:
            LOG.exception("Failed to load last UID")
        return 0

    def _save_last_uid(self, uid: int):
        try:
            with open(self.last_uid_file, "w") as f:
                f.write(str(uid))
            self.last_uid = uid
        except:
            LOG.exception("Failed to save last UID")

    def _load_processed_tasks(self):
        if os.path.exists(self.processed_tasks_file):
            try:
                return set(json.load(open(self.processed_tasks_file)))
            except:
                LOG.exception("Failed to load processed task list")
        return set()

    def _save_processed_tasks(self):
        try:
            json.dump(list(self.processed_tasks), open(self.processed_tasks_file, "w"))
        except:
            LOG.exception("Failed to save processed tasks")

    # ---------------------------
    # IMAP CONNECTION
    # ---------------------------

    def _connect(self):
        try:
            m = imaplib.IMAP4_SSL(self.imap_host, self.imap_port)
            m.login(self.imap_user, self.imap_pass)
            m.select(self.mailbox)
            return m
        except Exception:
            LOG.exception("IMAP connection failed")
            return None

    def _get_highest_uid(self, m):
        try:
            res, data = m.uid("search", None, "ALL")
            if res != "OK":
                return self.last_uid

            uids = [int(x) for x in data[0].split()] if data and data[0] else []
            return max(uids) if uids else self.last_uid
        except:
            LOG.exception("Failed to fetch highest UID")
            return self.last_uid

    # ---------------------------
    # TASK EXTRACTION (simple baseline)
    # ---------------------------

    def _extract_tasks(self, text: str) -> List[Dict]:
        tasks = []

        if not text:
            return tasks

        for line in text.splitlines():
            line = line.strip()
            if len(line.split()) < 3:
                continue

            # Avoid useless email footer stuff
            if any(x in line.lower() for x in ["unsubscribe", "http://", "https://"]):
                continue

            task = {
                "name": line[:80],
                "description": line,
                "priority": "Medium",
            }
            tasks.append(task)

        return tasks

    # ---------------------------
    # EMAIL POLLING
    # ---------------------------

    def poll_once(self):
        m = self._connect()
        if not m:
            return

        try:
            highest_uid = self._get_highest_uid(m)

            # First run: set last UID so old emails won't be processed
            if self.last_uid == 0:
                LOG.info(f"Initial UID set to: {highest_uid}")
                self._save_last_uid(highest_uid)
                m.logout()
                return

            # Fetch new emails
            search_range = f"(UID {self.last_uid + 1}:*)"
            res, data = m.uid("search", None, search_range)

            if res != "OK":
                LOG.warning("UID search failed")
                m.logout()
                return

            uids = [int(x) for x in data[0].split()] if data and data[0] else []
            new_uids = [uid for uid in uids if uid > self.last_uid]

            if not new_uids:
                LOG.info("No new emails")
                m.logout()
                return

            LOG.info(f"Found {len(new_uids)} new email(s)")

            # Process emails
            for uid in sorted(new_uids):
                try:
                    res, msg_data = m.uid("fetch", str(uid), "(RFC822)")
                    raw = msg_data[0][1]
                    msg = email.message_from_bytes(raw)

                    subject = email.header.decode_header(msg.get("Subject") or "")[0]
                    subject_text = (
                        subject[0].decode(subject[1] or "utf-8", errors="ignore")
                        if isinstance(subject[0], bytes)
                        else subject[0]
                    )

                    LOG.info(f"Processing email: {subject_text}")

                    body = ""
                    attachments_texts = []

                    # Process parts
                    for part in msg.walk():
                        content_disposition = part.get("Content-Disposition", "")

                        if part.get_content_maintype() == "multipart":
                            continue

                        if "attachment" in content_disposition.lower() or part.get_filename():
                            filename = part.get_filename() or f"att_{uid}"
                            path = os.path.join(tempfile.gettempdir(), filename)

                            with open(path, "wb") as f:
                                f.write(part.get_payload(decode=True))

                            LOG.info(f"Saved attachment: {path}")
                            text = extract_text_from_attachment(path)
                            if text:
                                attachments_texts.append(text)

                        else:
                            payload = part.get_payload(decode=True)
                            if payload:
                                charset = part.get_content_charset() or "utf-8"
                                body += payload.decode(charset, errors="ignore")

                    combined = subject_text + "\n" + body
                    for t in attachments_texts:
                        combined += "\n" + t

                    tasks = self._extract_tasks(combined)

                    # Create tasks in Zoho
                    for task in tasks:
                        key = f"{task['name']}||{task['description']}"
                        if key in self.processed_tasks:
                            LOG.info(f"Skipping duplicate: {task['name']}")
                            continue

                        resp = self.zoho.create_task(task)
                        if resp:
                            LOG.info(f"Task created: {task['name']}")
                            self.processed_tasks.add(key)
                            self._save_processed_tasks()
                        else:
                            LOG.error(f"Failed to create task: {task['name']}")

                    self._save_last_uid(uid)

                except:
                    LOG.exception("Error processing email")

            m.logout()

        except:
            LOG.exception("Error during poll loop")

    # ---------------------------
    # POLLING LOOP
    # ---------------------------

    def start_polling(self, interval_seconds=30):
        LOG.info("Starting email polling service")
        while True:
            self.poll_once()
            time.sleep(interval_seconds)
