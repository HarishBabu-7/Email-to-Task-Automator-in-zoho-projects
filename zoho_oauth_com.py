import os
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import webbrowser
import requests

# ⭐ UPDATE THESE WITH YOUR VALUES ⭐
CLIENT_ID = "1000.YWS6HEIUCQQESR2SYNKGJTQOMITIMN"
CLIENT_SECRET = "99924c39593833fc1aa79125d7c46a315681d7e1ed"
REDIRECT_URI = "http://localhost:8000/callback"

# ⭐ Correct Data Center (.com for your account)
AUTH_BASE = "https://accounts.zoho.com"
TOKEN_URL = "https://accounts.zoho.com/oauth/v2/token"

# Zoho Projects scopes required
SCOPES = [
    "ZohoProjects.projects.ALL",
    "ZohoProjects.tasks.ALL"
]

auth_code = None


class OAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global auth_code

        if "/callback" in self.path:
            query = urllib.parse.urlparse(self.path).query
            params = urllib.parse.parse_qs(query)

            auth_code = params.get("code", [None])[0]

            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h2>Auth Successful! You can close this window.</h2>")

            print("\nAuthorization Code:")
            print(auth_code)
        return


def run_local_server():
    """Start a temporary server to capture the auth code"""
    server = HTTPServer(("localhost", 8000), OAuthHandler)
    print("Waiting for Zoho OAuth callback on port 8000...\n")
    server.handle_request()


def get_tokens():
    """Exchange authorization code for access + refresh token"""
    global auth_code

    params = {
        "grant_type": "authorization_code",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "code": auth_code
    }

    print("\nExchanging authorization code for tokens...\n")

    res = requests.post(TOKEN_URL, data=params)
    print("TOKEN RESPONSE:")
    print(res.text)
    print("\n")
    return res.text


if __name__ == "__main__":
    scope_str = "%2C".join(SCOPES)  # URL encode commas

    auth_url = (
        f"{AUTH_BASE}/oauth/v2/auth?"
        f"scope={scope_str}"
        f"&client_id={CLIENT_ID}"
        f"&response_type=code"
        f"&access_type=offline"
        f"&redirect_uri={urllib.parse.quote(REDIRECT_URI)}"
        f"&prompt=consent"
    )

    print("Open this URL if browser does not open automatically:\n")
    print(auth_url + "\n")

    webbrowser.open(auth_url)
    run_local_server()

    if auth_code:
        get_tokens()
    else:
        print("ERROR: No authorization code received.")
