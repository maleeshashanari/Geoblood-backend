import random
import requests
from datetime import datetime

def generate_otp() -> str:
    """Generates a random 6-digit code (OTP)."""
    return str(random.randint(100000, 999999))

def send_otp_sms(target_phone_number: str, otp_code: str) -> bool:
    GATEWAY_URL = "http://192.168.8.196:8080/send-sms"  # 🔴 Update this with the actual IP and port from your Phone App
    
    # Get the current time including seconds (e.g., 14:35:02)
    current_time = datetime.now().strftime("%H:%M:%S")
    
    # 🔴 Append the time to the end of the message so each message is unique
    message_text = f"GeoBlood OTP: {otp_code}. Do not share this with anyone else. [Req: {current_time}]"
    
    payload = {
        "phone": target_phone_number,
        "message": message_text
    }
    
    try:
        # Send request to the phone
        response = requests.post(GATEWAY_URL, json=payload, timeout=5)
        
        if response.status_code == 200:
            print("✅ Great! The SMS was sent via the phone.")
            return True
        else:
            print(f"❌ Connected to the phone, but there was an issue: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Cannot find the phone. Check if the hotspot is connected: {e}")
        return False