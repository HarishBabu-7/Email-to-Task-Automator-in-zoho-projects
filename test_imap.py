import imaplib

print("Trying connection...")

try:
    m = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    print("CONNECTED!")
except Exception as e:
    print("ERROR:", e)
