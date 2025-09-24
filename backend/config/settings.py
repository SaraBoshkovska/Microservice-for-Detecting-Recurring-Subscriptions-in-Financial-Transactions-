"""Ova ni e konfiguraciskiot sistem"""
from typing import Annotated
from pydantic import AnyUrl, SecretStr, Field
from pydantic_settings import BaseSettings

"""BaseSettings e kako BaseModel od Pydantic, ama e specijalizirano za konfiguracii. Taka sto
moze da loadira vrednosti od environment variables odnosno, vo nasiotslucaj od .env fajlovite.
Go pravi istoto (validacija na vrednostite odnosno tipot na vrednostite) """
class Settings(BaseSettings):

    """Glavno mora da e url tip na podatok i plus dodava metadata (vo ovoj slucaj ne e nesto sto e neophodno)
    samo dodava plus info"""
    DATABASE_URL: Annotated[AnyUrl, str]

    """Za security keys imame deka se SecretStr odnosno deka ovie vrednosti nema da bidat isprintani vo logovite.
     Tie se citaat od environment variables ili od .env vo nasiot slucaj """
    JWT_SECRET: SecretStr
    RESET_TOKEN_SECRET: SecretStr
    VERIFICATION_SECRET: SecretStr

    FRONTEND_URL: str

    """kaj hostoto base type e string a extra metadata deka SMTP_HOST treba da ima minimum 3 bukvi ime.
    Kaj portata pak base type kazuva deka mora da e integer a treba da e pogolemo od 0 ili pomalo od 65536"""
    SMTP_HOST: Annotated[str, Field(min_length=3)]
    SMTP_PORT: Annotated[int, Field(gt=0, lt=65536)]
    SMTP_USER: Annotated[str, Field(pattern=r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$')]
    SMTP_PASSWORD:  Annotated[str, Field(min_length=8)]
    SMTP_FROM_EMAIL: str
    MAIL_FROM_NAME: str = "Track Your Subscriptions"
   

    SECRET_KEY:SecretStr

    class Config:
        env_file = ".env"
        extra="forbid"
    

settings=Settings()