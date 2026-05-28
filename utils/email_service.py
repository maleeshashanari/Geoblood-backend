import smtplib
import random
import os
import secrets


from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

SENDER_EMAIL = os.getenv("GMAIL_SENDER")
SENDER_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")


def generate_otp() -> str:
    """Generates a random 6-digit code (OTP)."""
    secure_rand = secrets.SystemRandom()
    return str(secure_rand.randint(100000, 999999))


def send_otp_email(target_email: str, otp_code: str) -> bool:
    """
    Sends an OTP code in HTML format to the given email address using Gmail.
    """
    try:
      
        message = MIMEMultipart("alternative")
        
        message["Subject"] = "GeoBlood - Account Verification Code"
        message["From"] = f"GeoBlood System <{SENDER_EMAIL}>"
        message["To"] = target_email

        # HTML email body for a nice visual appearance
        html = f"""
        <html>
          <body>
            <div style="font-family: Arial, sans-serif; padding: 20px; max-width: 500px; border: 1px solid #ddd; border-radius: 10px; text-align: center;">
                <h2 style="color: #E63946;">Welcome to GeoBlood!</h2>
                <p style="color: #555;">Thank you for joining us in our mission to save lives. Please use the OTP code below to verify your account.</p>
                <div style="margin: 20px 0; padding: 15px; background-color: #f4f4f4; border-radius: 8px;">
                    <h1 style="font-size: 36px; letter-spacing: 8px; color: #333; margin: 0;">{otp_code}</h1>
                </div>
                <p style="color: #999; font-size: 12px;">This code will expire in 5 minutes.</p>
            </div>
          </body>
        </html>
        """
        
        
        part = MIMEText(html, "html")
        message.attach(part)

       
        context = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        
        
        context.login(SENDER_EMAIL, SENDER_PASSWORD)
        
       
        context.sendmail(SENDER_EMAIL, target_email, message.as_string())
        
        # Close the connection
        context.quit()

        print(f"✅ Email OTP successfully sent to {target_email}!")
        return True
        
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        return False



        
def send_password_change_email(target_email: str) -> bool:
    try:
        message = MIMEMultipart("alternative")
        
        message["Subject"] = "GeoBlood - Password Change Confirmation"
        message["From"] = f"GeoBlood System <{SENDER_EMAIL}>"
        message["To"] = target_email

        html = f"""
        <html>
          <body>
            <div style="font-family: Arial, sans-serif; padding: 20px; max-width: 500px; border: 1px solid #ddd; border-radius: 10px; text-align: center;">
                <h2 style="color: #E63946;">Password Changed Successfully</h2>
                <p style="color: #555;">Your GeoBlood account password has been changed. If you did not initiate this change, please contact our support team immediately.</p>
            </div>
          </body>
        </html>
        """
        
        part = MIMEText(html, "html")
        message.attach(part)

        context = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        context.login(SENDER_EMAIL, SENDER_PASSWORD)
        context.sendmail(SENDER_EMAIL, target_email, message.as_string())
        context.quit()

        print(f"✅ Password change confirmation email sent to {target_email}!")
        return True
    except Exception as e:
        print(f"❌ Error sending password change email: {e}")
        return False        
    
    
def send_blood_request_email(donor_email: str, donor_name: str, hospital_name: str, blood_group: str, date: str, time: str, contact: str) -> bool:
    """අදාළ නගරයේ සිටින Donors ලාට හදිසි ලේ ඉල්ලීමේ පණිවිඩය යැවීම"""
    try:
        message = MIMEMultipart("alternative")
        message["Subject"] = f"URGENT: {blood_group} Blood Required at {hospital_name}!"
        message["From"] = f"GeoBlood Emergency <{SENDER_EMAIL}>"
        message["To"] = donor_email

        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; background-color: #f9f9f9; padding: 20px;">
            <div style="max-width: 600px; margin: auto; background: white; padding: 20px; border-top: 5px solid #E63946; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);">
                <h2 style="color: #E63946; text-align: center;">🚨 URGENT BLOOD DONATION NEEDED</h2>
                <p>Hello <strong>{donor_name}</strong>,</p>
                <p>A hospital in your city urgently needs your blood type (<strong>{blood_group}</strong>) to save a life. You are receiving this message because you are a registered superhero on GeoBlood!</p>
                
                <div style="background-color: #fff3f3; padding: 15px; border-left: 4px solid #E63946; margin: 20px 0;">
                    <p style="margin: 5px 0;">🏥 <strong>Hospital:</strong> {hospital_name}</p>
                    <p style="margin: 5px 0;">🩸 <strong>Blood Type:</strong> <span style="color: red; font-weight: bold; font-size: 18px;">{blood_group}</span></p>
                    <p style="margin: 5px 0;">📅 <strong>Date Needed:</strong> {date}</p>
                    <p style="margin: 5px 0;">⏰ <strong>Time:</strong> {time}</p>
                    <p style="margin: 5px 0;">📞 <strong>Contact:</strong> {contact}</p>
                </div>
                
                <p>If you are available to donate, please head to the hospital or contact them immediately. Your quick action could save a life today.</p>
                <p style="color: #888; font-size: 12px; text-align: center; margin-top: 30px;">Thank you for being a part of GeoBlood.</p>
            </div>
          </body>
        </html>
        """
        part = MIMEText(html, "html")
        message.attach(part)

        context = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        context.login(SENDER_EMAIL, SENDER_PASSWORD)
        context.sendmail(SENDER_EMAIL, donor_email, message.as_string())
        context.quit()
        return True
    except Exception as e:
        print(f"❌ Error sending emergency email to {donor_email}: {e}")
        return False    