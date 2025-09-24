from fastapi_users import FastAPIUsers
from .usermanager import get_user_manager, auth_backend
from backend.models.database import User
from uuid import UUID

fastapi_users = FastAPIUsers[User, UUID](
    get_user_manager,
    [auth_backend]  
)

current_active_user = fastapi_users.current_user(active=True)