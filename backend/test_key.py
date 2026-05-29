import os
import urllib.request
import urllib.error
import json

api_key = "AIzaSyDgZMG53jZuOdh25aV-FyZmiPQ8q2NxNxA"

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
data = json.dumps({"contents": [{"parts": [{"text": "Hello"}]}]}).encode("utf-8")
req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})

try:
    with urllib.request.urlopen(req) as response:
        print(response.status)
        print(response.read().decode("utf-8"))
except urllib.error.HTTPError as e:
    print(e.code)
    print(e.read().decode("utf-8"))
