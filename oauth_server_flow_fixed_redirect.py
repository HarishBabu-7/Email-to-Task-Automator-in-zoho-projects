import requests
from http.server import BaseHTTPRequestHandler, HTTPServer
import webbrowser
import urllib.parse

# 🔥 INSERT YOUR REAL CLIENT ID + SECRET HERE
CLIENT_ID = "1000.YWS6HEIUCQQESR2SYNKGJTQOMITIMN"
CLIENT_SECRET = "99924c39593833fc1aa79125d7c46a315681d7e1ed"

REDIRECT_URI = "http://localhost:8000/callback"

# 🔥 URL-encoded scopes (commas → %2C)
SCOPES = (
    "ZohoProjects.portals.READ%2C"
    "ZohoProjects.users.READ%2C"
    "ZohoProjects.projects.ALL%2C"
    "ZohoProjects.tasks.ALL%2C"
    "ZohoProjects.tasklists.ALL%2C"
    "ZohoProjects.status.READ"
)

class OAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)

        if "code" in params:
            code = params["code"][0]
            print("\nReceived OAuth code:", code)

            token_url = "https://accounts.zoho.com/oauth/v2/token"
            data = {
                "grant_type": "authorization_code",
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "redirect_uri": REDIRECT_URI,
                "code": code
            }

            print("\nExchanging code for tokens...")
            r = requests.post(token_url, data=data)
            print("Status:", r.status_code)
            print("Body:", r.text)

            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(b"Authorization successful. You may close this window.")
        else:
            self.send_response(400)
            self.end_headers()

def main():
    auth_url = (
        "https://accounts.zoho.com/oauth/v2/auth?"
        f"scope={SCOPES}&"
        f"client_id={CLIENT_ID}&"
        "response_type=code&"
        "access_type=offline&"
        f"redirect_uri={REDIRECT_URI}"
    )

    print("\nOpening browser for OAuth consent...")
    webbrowser.open(auth_url)

    # Start listener on port 8000 to match authorized redirect URI
    httpd = HTTPServer(('localhost', 8000), OAuthHandler)
    print("Waiting for OAuth redirect on http://localhost:8000/callback ...")
    httpd.handle_request()

if __name__ == "__main__":
    main()
