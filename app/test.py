import requests

url = "http://localhost:8000/predict"

# Test 1 - Positive
r1 = requests.post(url, json={"text": "This movie was absolutely fantastic! I loved every minute."})
print(r1.json())

# Test 2 - Negative  
r2 = requests.post(url, json={"text": "Terrible movie. Complete waste of time, totally boring."})
print(r2.json())

# Test 3 - Your own text
r3 = requests.post(url, json={"text": "The acting was okay but the story was very confusing."})
print(r3.json())