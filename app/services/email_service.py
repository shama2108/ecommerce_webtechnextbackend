import os
# pyrefly: ignore [missing-import]
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from dotenv import load_dotenv

load_dotenv()

mail_username = os.getenv("MAIL_USERNAME")
mail_password = os.getenv("MAIL_PASSWORD")
mail_server = os.getenv("MAIL_SERVER", "")
mail_port = os.getenv("MAIL_PORT", 587)
mail_from = os.getenv("MAIL_FROM", "test@test.com")
mail_starttls = os.getenv("MAIL_STARTTLS", "True").lower() in ("true", "1", "yes", "t")
mail_ssl_tls = os.getenv("MAIL_SSL_TLS", "False").lower() in ("true", "1", "yes", "t")

if mail_username and mail_password and mail_server and mail_username != "your_email@gmail.com":
    conf = ConnectionConfig(
        MAIL_USERNAME=mail_username,
        MAIL_PASSWORD=mail_password,
        MAIL_FROM=mail_from,
        MAIL_PORT=int(mail_port),
        MAIL_SERVER=mail_server,
        MAIL_STARTTLS=mail_starttls,
        MAIL_SSL_TLS=mail_ssl_tls,
        USE_CREDENTIALS=True,
        VALIDATE_CERTS=True
    )
    fast_mail = FastMail(conf)
else:
    fast_mail = None

async def send_otp_email(email_to: str, otp_code: str):
    """
    Sends an OTP email. If SMTP is not configured, just logs it.
    """
    if not fast_mail:
        print(f"SMTP NOT CONFIGURED. MOCK EMAIL: Sending OTP '{otp_code}' to '{email_to}'")
        return

    html = f"""
    <html>
        <body>
            <h2>Your Verification Code</h2>
            <p>Please use the following OTP to verify your email address. It will expire in 15 minutes.</p>
            <h1 style="color: #4CAF50;">{otp_code}</h1>
            <p>If you did not request this, please ignore this email.</p>
        </body>
    </html>
    """

    message = MessageSchema(
        subject="Your Verification Code",
        recipients=[email_to],
        body=html,
        subtype=MessageType.html
    )

    try:
        await fast_mail.send_message(message)
        print(f"Sent OTP email to {email_to}")
    except Exception as e:
        print(f"Failed to send email to {email_to}: {e}")
