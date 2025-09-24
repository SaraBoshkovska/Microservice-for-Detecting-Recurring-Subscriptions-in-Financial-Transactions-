from fastapi_mail import FastMail, ConnectionConfig
from backend.config.settings import settings

conf= ConnectionConfig(
    MAIL_USERNAME=settings.SMTP_USER,
    MAIL_PASSWORD=settings.SMTP_PASSWORD,
    MAIL_FROM=settings.SMTP_FROM_EMAIL,
    MAIL_FROM_NAME=settings.MAIL_FROM_NAME,
    MAIL_SERVER=settings.SMTP_HOST,
    MAIL_PORT=settings.SMTP_PORT,
    MAIL_STARTTLS=True,  
    MAIL_SSL_TLS=False,    
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
    TIMEOUT=10,
    TEMPLATE_FOLDER=None   
 
)

fm = FastMail(conf)