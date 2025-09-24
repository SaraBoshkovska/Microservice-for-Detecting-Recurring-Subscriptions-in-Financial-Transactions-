from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi_users import FastAPIUsers

from uuid import UUID

from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

from backend.config.security import SecretManager
from contextlib import asynccontextmanager

from backend.auth.usermanager import auth_backend, get_user_manager
from backend.auth.dependencies import fastapi_users
from backend.models.schemas import UserRead, UserCreate, UserUpdate

from backend.models.database import User, engine, Base

from backend.routes.categories import router as category_router
from backend.routes.transactions import router as transaction_router
from backend.routes.detected_subscriptions import router as detected_router
from backend.routes.subscriptions import router as subscription_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    SecretManager.validate_secrets()

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

app = FastAPI(lifespan=lifespan)

"""Vo momentov ova ne se koristi"""
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000","http://127.0.0.1:3000"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(
    fastapi_users.get_auth_router(auth_backend),
    prefix="/auth/jwt",
    tags=["auth"],
)

app.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate),
    prefix="/auth",
    tags=["auth"],
)

app.include_router(
    fastapi_users.get_reset_password_router(),
    prefix="/auth",
    tags=["auth"],
)


app.include_router(
    category_router,
    tags=["categories"]
)

app.include_router(
    subscription_router,
    tags=["subscriptions"]
)

app.include_router(
    transaction_router

)

app.include_router(
    detected_router,
    tags=["detected"]
)



