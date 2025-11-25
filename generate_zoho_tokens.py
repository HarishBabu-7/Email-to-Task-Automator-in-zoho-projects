import http.server
import socketserver
import threading
import requests
import webbrowser
import urllib.parse

CLIENT_ID = "1000.YWS6HEIUCQQESR2SYNKGJTQOMITIMN"
CLIENT_SECRET = "99924c39593833fc1aa79125d7c46a315681d7e1ed"
REDIRECT_URI = "http://localhost:8000/callback"

SCOPES = ",".join([
    "ZohoProjects.portals.READ",
    "ZohoProjects.projects.READ",
    "ZohoProjects.tasks.READ",
    "ZohoProjects.tasks.CREATE",
    "ZohoProjects.tasks.UPDATE",
    "ZohoProjects.users.READ",
])

AUTH_URL = (
    "https://accounts.zoho.com/oauth/v2/auth"
    f"?scope={SCOPES}"
    f"&client_id={CLIENT_ID}"
    "&response_type=code"
    "&access_type=offline"
    f"&redirect_uri={REDIRECT_URI}"
)


received_code = None


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        global received_code

        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        if "code" in params:
            received_code = params["code"][0]
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h1>Authorization successful</h1>You can close this tab.")
        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Missing code")


def start_server():
    with socketserver.TCPServer(("", 8000), Handler) as httpd:
        httpd.handle_request()


def exchange_code_for_tokens(code):
    token_url = "https://accounts.zoho.com/oauth/v2/token"

    data = {
        "grant_type": "authorization_code",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uri": REDIRECT_URI,
        "code": code,
    }

    resp = requests.post(token_url, data=data)
    print("\nToken Response:", resp.status_code)
    print(resp.text)


if __name__ == "__main__":
    print("\nStarting local server on http://localhost:8000/callback\n")

    server_thread = threading.Thread(target=start_server)
    server_thread.daemon = True
    server_thread.start()

    print("Opening browser for authorization...")
    webbrowser.open(AUTH_URL)

    print("\nWaiting for Zoho to redirect with code...\n")

    while received_code is None:
        pass

    print("Code received:", received_code)

    exchange_code_for_tokens(received_code)
