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