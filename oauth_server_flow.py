import requests
from http.server import BaseHTTPRequestHandler, HTTPServer
import webbrowser
import urllib.parse

CLIENT_ID = "<YOUR_CLIENT_ID>"
CLIENT_SECRET = "<YOUR_CLIENT_SECRET>"
REDIRECT_URI = "http://localhost:8080/"
SCOPES = (
    "ZohoProjects.portals.READ,"
    "ZohoProjects.users.READ,"
    "ZohoProjects.projects.ALL,"
    "ZohoProjects.tasks.ALL,"
    "ZohoProjects.tasklists.ALL,"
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

    httpd = HTTPServer(('localhost', 8080), OAuthHandler)
    print("Waiting for OAuth redirect...")
    httpd.handle_request()

if __name__ == "__main__":
    main()
