import requests

PORTAL_ID = "906855467"     # your portal id
ACCESS_TOKEN = "1000.69310a690855069827060fc3759167ce.28d1db4c7f77ea69962d5bfab7354db8"   # temporary test token

url = f"https://projectsapi.zoho.com/restapi/portal/{PORTAL_ID}/projects/"

headers = {
    "Authorization": f"Zoho-oauthtoken {ACCESS_TOKEN}",
    "Content-Type": "application/json"
}

print("Testing GET /projects ...")
resp = requests.get(url, headers=headers)

print("Status Code:", resp.status_code)
print("Response Body:", resp.text)
