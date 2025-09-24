"""OVA SE KORISTI SAMO AKO NEMA .ENV"""

import secrets
from datetime import datetime, timedelta
from typing import Dict
from backend.config.settings import settings

class SecretManager:

    """cls._secrets e dictionary sto sodrzi secrets. na primer:
    {
  "JWT_SECRET": {
    "value": "...secure string...",
    "expires": datetime(2025, 8, 30, 20, 30)
  }
}
    
    
    """
    _secrets: Dict[str, dict] = {}
    """
    Prvo gledame dali postoi vrednost za secret vo .env fajlot, a ako ne postoi, togas nov random secret
    ke se generira sekoj chas.
    togas so get_secret gledame dali postoi vrednosta vo _secrets, ako ne postoi ili e expired, 
    togas ja povikuvame funkcijata rotate_secret za da dobieme nov secret.
    """
    @classmethod
    def get_secret(cls, name: str, default: str | None = None) -> str:

        if hasattr(settings, name):
            secret = getattr(settings, name).get_secret_value()
            if secret:
                return secret

        if name not in cls._secrets or cls._is_expired(name):
            cls._rotate_secret(name)
        return cls._secrets[name]["value"] or default
    
    """Ako secret so odredenoto ime ne postoi togas go tretira kako da e ponisten odnosno expired
    (so cel sistemot da znae deka treba da generira novo)
    Ako postoi vo dictionary togas se gleda koga mu e expiry time, pa ako momentalnoto vreme e pogolemo od
     toa vreme koe sto se naogja vo dictionary kako vrednost togas the secret se tretira kako da e expired.
    Znaci ova gleda dali secret seuste postoi i dali negovoto vreme istece. Ako isteklo ili ne postoi togas vrakja True
    ako ne togas false (stil valid).  
     """
    @classmethod
    def _is_expired(cls, name: str) -> bool:
       
        if name not in cls._secrets:
            return True
        return datetime.now() > cls._secrets[name]["expires"]
    
    """Ova rotira nov secret key dokolku secret key veke ne postoi odnosno go nema vo dictionary  ili expire-nal.
    Inakus sekoj secret key trae okolku 1h"""
    @classmethod
    def _rotate_secret(cls, name: str):
        cls._secrets[name] = {
            "value": cls._generate_secure_string(),
            "expires": datetime.now() + timedelta(hours=1)
        }
    """So secrets modulot od python generira random vrednost. URL safe e (so pomosh na fnkcijata token_urlsafe)
    Se koristi za da se napravi nov secret key"""
    @staticmethod
    def _generate_secure_string(length: int = 32) -> str:
        return secrets.token_urlsafe(length)
    
    
    @classmethod
    def validate_secrets(cls):
        required = ["JWT_SECRET", "DB_ENCRYPTION_KEY", "RESET_TOKEN_SECRET"]
    
        missing = [name for name in required if not SecretManager.get_secret(name)]
        if missing:
            raise RuntimeError(f"Missing secrets: {', '.join(missing)}")

    
JWT_SECRET = SecretManager.get_secret("JWT_SECRET") 
DB_ENCRYPTION_KEY = SecretManager.get_secret("DB_ENCRYPTION_KEY")