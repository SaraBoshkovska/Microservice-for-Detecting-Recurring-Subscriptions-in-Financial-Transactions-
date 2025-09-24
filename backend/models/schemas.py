"""Pydantic e biblioteka na python sto definira data modeli odnosno shemi koristejki Python klasi.
Ovie modeli avtomatski validiraat input data (pr type checking, required fields etc.) i konvertiraat
podatoci vo tocni tipovi i so niv imame serijalizacija odnosno konvertira objekti vo Json format za odgovori.
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import date,datetime
from uuid import UUID
from fastapi_users import schemas
import backend.models.enumss as enumss
from typing import List

class Category(BaseModel):
    id : UUID
    name_category: str
    model_config = ConfigDict(from_attributes=True)

class CategoryCreate(BaseModel):
    name_category: str
    
class SubscriptionBase(BaseModel):
    name: str
    payment: float
    currency: enumss.CurrencyEnum = enumss.CurrencyEnum.dollar

class SubscriptionCreate(SubscriptionBase):
    category_ids: List[UUID] = []

class SubscriptionUpdate(SubscriptionBase):

    category_ids: List[UUID] | None = None

"""orm_mode=True mu dava na Pydantic da  cita podatoci od SQLAlchemy ORM objektite.

"""
class Subscription(BaseModel):
    id: UUID
    name: str = Field(..., alias="name_subscription")
    payment: float
    currency: enumss.CurrencyEnum
    categories: List[Category] = Field(default_factory=list)

    class Config:
        from_attributes = True
        validate_by_name = True

"""Primer ova e pydantic model koj se koristi za requests koi doagjaat od API-to. EmailStr go validira inputot deka e 
vistinski email odnosno deka ima forma na email, pa pr ako prati nesto sto ne e email FastAPI go rejecta requestot so 422 error"""
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserRead(schemas.BaseUser[UUID]):

    first_name: str
    last_name: str

class UserCreate(schemas.BaseUserCreate):
    
    first_name: str
    last_name: str

class UserUpdate(schemas.BaseUserUpdate):
    pass

"""Koga endpointot ke vrati nazad ORM objekt (kako na primer SQLAlchemy Transaction instanca), FastAPI go prenesuva toa preku
Pydantic shemata koja e definirana vo response_model od endpointot i se konvertira vratenoto vo clean JSON."""
class TransactionBase(BaseModel):
    subscription_id: UUID
    amount: float
    currency: enumss.CurrencyEnum = enumss.CurrencyEnum.dollar
    transaction_date: date

    class Config:
        from_attributes = True

class TransactionCreate(TransactionBase):
    pass

class TransactionRead(TransactionBase):
    id: UUID
    user_id: UUID
    created_at: datetime

class SummaryMonth(BaseModel):
    month: int
    total_amount: float
    

class SummaryYear(BaseModel):
    year: int
    total_amount: float

class SubscriptionSimple(BaseModel):
    id: UUID
    name_subscription: str
    class Config:
        from_attributes = True

class DetectedSubscription(BaseModel):
    id: UUID
    subscription: SubscriptionSimple
    amount: float
    frequency: str
    first_seen: date
    last_seen: date
    class Config:
        from_attributes = True

