import requests

# 🔴 1. Paste the exact link shown in your Phone App here
GATEWAY_URL = "http://192.168.8.196:8080/send-sms" 

# 🔴 2. The number you want to send the message to (your other number or a friend's)
target_phone = "+94771720321" 

# Many SMS Gateway Apps expect a JSON format like this.
# (Check the app's documentation/examples; these keys 'phone' and 'message' might differ)
payload = {
    "phone": target_phone,
    "message": "Hello! This is a GeoBlood SMS test. The phone is working as a server!"
}

print(f"Sending request to [{GATEWAY_URL}]...")

try:
    # Connect from the laptop to the phone
    response = requests.post(GATEWAY_URL, json=payload, timeout=10)
    
    if response.status_code == 200:
        print("✅ Great! Connected to the phone via the app and sent the message.")
        print("Now check if the SMS actually went from the phone!")
    else:
        print(f"❌ Connected to the phone, but the app returned an error: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print("❌ Cannot find the phone from the laptop.")
    print("Possible reasons:")
    print("1. Check if the laptop is connected to the phone's hotspot.")
    print("2. Verify that you entered the IP address and port shown in the app correctly.")
    print(f"Technical error: {e}")