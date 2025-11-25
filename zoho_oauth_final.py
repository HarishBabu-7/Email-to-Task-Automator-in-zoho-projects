import http.server
import socketserver
import threading
import urllib.parse
import requests
import webbrowser

CLIENT_ID = "1000.YWS6HEIUCQQESR2SYNKGJTQOMITIMN"   # <-- YOUR CLIENT ID
CLIENT_SECRET = "99924c39593833fc1aa79125d7c46a315681d7e1ed"                # <-- ADD YOUR SECRET
REDIRECT_URI = "http://localhost:8000/callback"
ACCOUNTS_URL = "https://accounts.zoho.com"

# ===== FINAL REQUIRED SCOPES =====
SCOPES = (
    "ZohoProjects.portals.READ,"
    "ZohoProjects.users.READ,"
    "ZohoProjects.projects.READ,"
    "ZohoProjects.tasks.READ,"
    "ZohoProjects.tasks.CREATE,"
    "ZohoProjects.tasks.UPDATE,"
    "ZohoProjects.tasklists.READ"
)

# ----------------------------------------------

class OAuthHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if "/callback" in self.path:
            query = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(query)
            code = params.get("code", [""])[0]

            print("\nReceived OAuth code:", code)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Authorization successful! You can close this window.")

            oauth_code_holder["code"] = code


def start_server():
    with socketserver.TCPServer(("", 8000), OAuthHandler) as httpd:
        httpd.serve_forever()


oauth_code_holder = {"code": None}

# Start redirect server
threading.Thread(target=start_server, daemon=True).start()
print(f"\nWaiting for OAuth redirect on {REDIRECT_URI} ...")

# Build auth URL
auth_url = (
    f"{ACCOUNTS_URL}/oauth/v2/auth?"
    f"scope={SCOPES}&"
    f"client_id={CLIENT_ID}&"
    f"response_type=code&"
    f"access_type=offline&"
    f"redirect_uri={REDIRECT_URI}"
)

print("\nOpening browser for OAuth consent...")
webbrowser.open(auth_url)

# Wait until code arrives
while oauth_code_holder["code"] is None:
    pass

# Exchange code for tokens
print("\nExchanging code for tokens...")
token_url = f"{ACCOUNTS_URL}/oauth/v2/token"

data = {
    "grant_type": "authorization_code",
    "client_id": CLIENT_ID,
    "client_secret": CLIENT_SECRET,
    "redirect_uri": REDIRECT_URI,
    "code": oauth_code_holder["code"]
}

resp = requests.post(token_url, data=data)
print("Status:", resp.status_code)
print("Body:", resp.text)
