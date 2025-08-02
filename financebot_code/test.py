import requests
import json

url = "https://api.au-syd.assistant.watson.cloud.ibm.com/instances/06f9cefa-e137-4b58-96e6-4224e0d945a4"
api_key = "YLXm4Wt2S_-vjPr-9i-qoGabpUaIrsZSXU4SDZuIWJ9D5"

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

payload = {
    "input_data": [
        {
            "fields": ["text"],
            "values": [["Write a poem about IBM Cloud"]]
        }
    ]
}

response = requests.post(url, headers=headers, json=payload)

print(response.json())