import http.server
import socketserver
import webbrowser
import urllib.parse
import requests

CLIENT_ID = "1000.YWS6HEIUCQQESR2SYNKGJTQOMITIMN"
CLIENT_SECRET = "99924c39593833fc1aa79125d7c46a315681d7e1ed"
REDIRECT_URI = "http://localhost:8000/callback"
ACCOUNTS_BASE = "https://accounts.zoho.com"

SCOPES = (
    "ZohoProjects.projects.ALL,"
    "ZohoProjects.tasks.ALL,"
    "ZohoProjects.tasklists.ALL"
)

AUTH_URL = (
    f"{ACCOUNTS_BASE}/oauth/v2/auth?"
    f"scope={urllib.parse.quote(SCOPES)}&"
    f"client_id={CLIENT_ID}&"
    f"response_type=code&"
    f"access_type=offline&"
    f"redirect_uri={urllib.parse.quote(REDIRECT_URI)}&"
    f"prompt=consent"
)

authorization_code = None

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        global authorization_code
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        if "code" in params:
            authorization_code = params["code"][0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Auth Successful! You can close this window.")
        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Error: No code received.")

def main():
    print("Opening browser for Zoho consent...")
    webbrowser.open(AUTH_URL)

    with socketserver.TCPServer(("", 8000), Handler) as httpd:
        print("Waiting for callback on port 8000...")
        httpd.handle_request()

    print("\nAuthorization Code:\n", authorization_code)

    # Exchange code → tokens
    token_url = f"{ACCOUNTS_BASE}/oauth/v2/token"
    data = {
        "code": authorization_code,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code"
    }

    res = requests.post(token_url, data=data)
    print("\nTOKEN RESPONSE:\n", res.text)

if __name__ == "__main__":
    main()
