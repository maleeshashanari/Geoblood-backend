import smtplib
import random
import os

# TODO 1: Import 'MIMEText' and 'MIMEMultipart' from Python's built-in email library.
# 🔍 Hint: Google -> "python how to import MIMEText and MIMEMultipart"
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

SENDER_EMAIL = os.getenv("GMAIL_SENDER")
SENDER_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")


def generate_otp() -> str:
    """Generates a random 6-digit code (OTP)."""
    # TODO 2: Use the 'random' module to generate a random integer between 100000 and 999999.
    # 🔍 Hint: Google -> "python random integer between two numbers"
    return str(random.randint(100000, 999999))


def send_otp_email(target_email: str, otp_code: str) -> bool:
    """
    Sends an OTP code in HTML format to the given email address using Gmail.
    """
    try:
        # TODO 3: Initialize the email message as a "multipart/alternative" object.
        # This allows us to send nicely formatted HTML emails instead of just plain text.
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
        
        # TODO 4: Convert the HTML string above into a MIMEText object.
        part = MIMEText(html, "html")
        message.attach(part)

        # TODO 5: Connect to the Gmail SMTP server using a secure SSL connection on port 465.
        # 🔍 Hint: Google -> "python smtplib.SMTP_SSL gmail"
        context = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        
        # TODO 6: Log in to the sender email account using the credentials from the .env file.
        context.login(SENDER_EMAIL, SENDER_PASSWORD)
        
        # TODO 7: Send the email! You need to pass the sender, the target, and the message as a string.
        # 🔍 Hint: Google -> "python smtplib sendmail message as string"
        context.sendmail(SENDER_EMAIL, target_email, message.as_string())
        
        # Close the connection
        context.quit()

        print(f"✅ Email OTP successfully sent to {target_email}!")
        return True
        
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        return False



        