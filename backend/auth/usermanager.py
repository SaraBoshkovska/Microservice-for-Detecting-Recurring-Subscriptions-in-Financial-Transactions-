from fastapi import Depends, Request
from fastapi_users import BaseUserManager, UUIDIDMixin, InvalidPasswordException
from fastapi_users.authentication import AuthenticationBackend,  JWTStrategy, BearerTransport
from backend.models import database 
import re
from backend.models import schemas
from backend.config.security import JWT_SECRET, SecretManager
from backend.config.settings import settings
from uuid import UUID

from backend.models.database import get_user_db

from sqlalchemy.orm import Session

from typing import Annotated

from fastapi_mail import MessageSchema
from backend.mail import fm

from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase

"""So ova definirame kako tokenite ke bidat prateni pomegju klientot i serverot.
Bearer znaci deka ke bidat isprateni preku Authorization: Bearer <jwt-token> headerot
tokenUrl kazuva na FastAPI Users kade klientot doagja do token(the login endpoint)"""
bearer_transport = BearerTransport(tokenUrl="auth/login")

"""JWTStrategy kazuva kako JWT tokenite se kreirani, potpisani i validirani.
od .env se zema JWT_SECRET sto e klucot za potpisuvanje, pa koga ke dojde request so se token,
se validira tokenot so ovoj JWT_SECRET. Tokenot e validen 3600sekundi odnosno 1h, posle toa tokenot se brise
i userot ke treba povtorno da se logira"""
def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=JWT_SECRET, lifetime_seconds=3600 )

"""kako se dvizat tokenite i kako se rakuva so niv."""
auth_backend = AuthenticationBackend(
    name="jwt",
    transport=bearer_transport,
    get_strategy=get_jwt_strategy
)

"""MessageSchema e data model koj e daden preku fastapi-mail i go opisuva mailot 
koj bi se ispratil od serverot do korisnikot."""
async def send_email(to_email: str, subject: str, body: str ):
    message = MessageSchema(
        subject=subject,
        recipients=[to_email],
        body=body,
        subtype="html"
    )

    await fm.send_message(message)

"""Imam definirano vo klasa UserManager FastAPI Users hook koi sto se izvrsuvaat otkako korisnikot ke se kreira"""
class UserManager(UUIDIDMixin, BaseUserManager[database.User, UUID]):
    reset_password_token_secret = SecretManager.get_secret("RESET_TOKEN_SECRET")
    verification_token_secret = SecretManager.get_secret("VERIFICATION_SECRET")
    
    """otkako kotisnikot ke se kreira, se prakja welcome message"""
    async def on_after_register(self, user: database.User, request: Request | None = None):
       
        subject="Welcome!"
        recipients=[user.email]
        body=f"Hello {user.first_name} {user.last_name}, <br><br> Thank you for registering!"
        await send_email(user.email, subject, body)
       
    """
    async def on_after_update(
        self, 
        user: database.User, 
        db: Annotated[Session, Depends(get_user_db)],
        update_dict: dict[str, any], 
        request: Request | None = None
    ):

        for field, new_value in update_dict.items():
            
            old_value = getattr(user, field, None)

            if old_value != new_value:
                log_entry = database.UserUpdateLog(
                    user_id=user.id,
                    field=field,
                    old_value=str(old_value),  
                    new_value=str(new_value)
                )
                db.add(log_entry)
       
        db.commit()

        return await super().on_after_update(user, update_dict, request)
    """

    """Koga userot ke klikne deka go zaboravil svojot password, backendot generira reset token (jwt) koj go sodrzi id-to na userot i expiry.
    Go potpisuva toj token so RESET_TOKEN_SECRET, i tokenot se prakja do on_after_forgot_password hook. Koga emailot ke se isprati za resetiranje
    go dodavame tokenot vo linkot koj pokazuva kon nasiot frontend i koga korisnikot ke go klikne linkot. React go vadi token query parametarot
    a potoa userot vnesuva nov password, pa backendot verificira dali tokenot e validen so istiot RESET_TOKEN_SECRET. Ako e validen i ne e pominat
    negoviot traen rok, se resetira passwordot."""
    async def on_after_forgot_password(
        self, user: database.User, token: str, request: Request| None = None
    ):
        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"

        await send_email(
        to_email=user.email,
        subject="Password Reset Request",
        body=f"""
        <h2>Password Reset</h2>
        <p>Click <a href="{reset_url}">here</a> to reset your password.</p>
        """)

    async def on_after_request_verify(
        self, user: database.User, token: str, request: Request | None = None
    ):
        verify_url = f"{settings.FRONTEND_URL}/verify?token={token}"
        subject = "Email Verification"
        body = f"Hi {user.first_name},<br><br>Click to verify your email: {verify_url}"
        await send_email(user.email, subject, body)

    async def validate_password(self, password:str, user: schemas.UserCreate):
        if len(password) < 8:
            raise InvalidPasswordException(
                reason="Password should be at least 8 characters")
        if not re.search(r"\d", password):
            raise InvalidPasswordException(
                reason="Password must contain at least one number")
        if not re.search(r"[A-Z]", password):
            raise InvalidPasswordException(
                reason="Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", password):
            raise InvalidPasswordException(
                reason="Password must contain at least one lowercase letter")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            raise InvalidPasswordException(
                reason="Password must contain at least one special character")
        reason="Logged in"
        return reason


async def get_user_manager(user_db: SQLAlchemyUserDatabase = Depends(get_user_db)):
    yield UserManager(user_db)
    
