import uuid

from typing import AsyncGenerator

import sqlalchemy as db

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import ForeignKey, Enum, Table, Column, text, String, Double, Date, TIMESTAMP
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine,async_sessionmaker

from fastapi_users_db_sqlalchemy import SQLAlchemyBaseUserTableUUID
from fastapi_users.db import SQLAlchemyUserDatabase


import backend.models.enumss as enumss
from backend.config.settings import settings

'''
Koristime async engine za da mozeme da koristime asinhroni operacii na database-ot so pomos na SQLAlchemy. Ovoj mikroservis (FastAPi)
poddrzuva asinhroni endpoints sto moze da poddrzi poveke requests bez da blokira.
Koga koristime create_async_engine i AsyncSession ova mu dozvoluva na nasiot kod da vrsi database queries bez da go blokira
event loop-ot i so toa se zgolemuva skalabilnosta i performansata. 
Ova e najdobro zatoa sto FastAPI e asinhron web framework.
'''

"""
-engine e toa preku koe se konektirame do databazata
create_async_engine go kreira toj async engine za da moze da pravime async/await so database queries
-so async_sessionmaker dobivame fresh sesija koja e konektirana do db i so nejze se razgovara so db (moze da se)
pravat razlicni operacii
-so expire_on_commit=False znaci nema da mora da se reload-ne objektot od DB za da moze da se pristapi do vrednostite pak.
"""
engine = create_async_engine(str(settings.DATABASE_URL))
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

"""
Base  e base klasa za site modeli odnosno tabeli, taka sto pr kaj User(Base), kazuvame deka se raboti za python klasa i istata
ja mapirame vo SQL tabela narecena user(vidi dole), dodeka koloite koi gi pisuvame (id,first_name itn) se mapiraat vo table koloni
Site klasi nasleduvaat od Base klasata. Base zaedno so ORM sistemot (sistemot koj dozvoluva da se koristat normalni python klasi) za da moze
da razgovara so nasata database, namesto da se pisuva raw sql. Toa se User, Transaction i drugite klasi.
SqlAlchemy koristi base klasata za da sobere metadata za site modeli koi se definirani (table names, columns, relationships)
"""
Base = declarative_base()

"""
Pravime AsyncGenerator preku koj  dobivame AsyncSession koga ke ja povikame ovaa funkcija .
async with async_session_maker as session pravi da sesijata bide avtomatski opened pri startuvanje i
avtomatski da se iskluci koga ke sme gotovi, i da ima error i da nema. Odnosno so yield, db sesijata e 
available na endpointot koga ke se pristapi do nego, a posle se zatvara koga ke go napustime toj endpoint
"""

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        yield session


async def get_user_db() -> AsyncGenerator[SQLAlchemyUserDatabase, None]:
    async with async_session_maker() as session:
        yield SQLAlchemyUserDatabase(session, User)



subscription_category = Table(
    "subscription_category",
    Base.metadata,
    Column("subscription_id", UUID(as_uuid=True), ForeignKey("subscriptions.id"), primary_key=True),
    Column("category_id", UUID(as_uuid=True), ForeignKey("category.id"), primary_key=True)
)

"""
SQLAlchemyBaseUserTableUUID e dadeno od preku fastapi users sto e base class i e predefiniran SQLAlchemy model
sto gi ima site polinja za tipicen user table kako email,password itn. i plus ID
__tablename__ e special class attribute sto kazuva na SQLAlchemy deka ovaa python klasa(i site dr) se mapira na tabelata
narecena "user" na pr, sto se naogja vo databazata
"""
class User(SQLAlchemyBaseUserTableUUID, Base):

    __tablename__ = "user"
    """ id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)"""
    first_name=db.Column(db.String(30), nullable=False)
    last_name=db.Column(db.String(40), nullable=False)

    update_logs = relationship("UserUpdateLog", back_populates="user")

    transactions = relationship("Transaction", back_populates="user")
    detected_subscriptions = relationship("DetectedSubscription", back_populates="user")

class UserUpdateLog(Base):
    __tablename__ = 'user_update_log'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(UUID(as_uuid=True), ForeignKey('user.id'), index=True)
    field = db.Column(db.String(50), nullable=False)
    old_value = db.Column(db.String(255), nullable=True)
    new_value = db.Column(db.String(255), nullable=True)
    timestamp = db.Column(db.TIMESTAMP, nullable=False, server_default=db.text('CURRENT_TIMESTAMP'))

    user = relationship("User", back_populates="update_logs")

    def __repr__(self):
        return f"<UserUpdateLog(id={self.id}, user_id={self.user_id}, field={self.field}, timestamp={self.timestamp})>"

class Category(Base):

    __tablename__ = "category"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4,server_default=db.text("gen_random_uuid()"))
    name_category=db.Column(db.String(40), nullable=False)

    subscriptions = relationship("Subscriptions", secondary=subscription_category, back_populates="categories")

class Subscriptions(Base):

    __tablename__ = "subscriptions"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
  
    name_subscription=db.Column(db.String(50), nullable=False)
    payment=db.Column(db.Double,nullable=False)
    currency=db.Column(Enum(enumss.CurrencyEnum, name="currency_type"), nullable=False)

   
    categories = relationship("Category", secondary=subscription_category, back_populates="subscriptions")

class Transaction(Base):
    __tablename__ = "transaction"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)

    subscription_id = Column(
      UUID(as_uuid=True),
      ForeignKey("subscriptions.id"),
      nullable=True,
    )

    amount = Column(Double, nullable=False)
    currency = Column(
      Enum(enumss.CurrencyEnum, name="currency_type"),
      nullable=False,
      server_default=text(f"'{enumss.CurrencyEnum.dollar.value}'"),
    )
    transaction_date = Column(Date, nullable=False)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    user = relationship("User", back_populates="transactions")
    subscription = relationship("Subscriptions")

""" Povrzano e so subs z.s treba da znaeme koj servis e detektiran najcesto da se odbira"""
class DetectedSubscription(Base):

    __tablename__ = "detected_subscription"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = db.Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=True)
    
    subscription_id = Column(UUID(as_uuid=True), ForeignKey("subscriptions.id"), nullable=False)
    subscription    = relationship("Subscriptions")
    
    amount = db.Column(db.Double, nullable=True)
    currency = db.Column(Enum(enumss.CurrencyEnum, name = "currency_type"), nullable=True)
    frequency = db.Column(db.String(20), nullable=True)
    first_seen= db.Column(db.Date, nullable=True)
    last_seen= db.Column(db.Date, nullable=True)

    user = relationship("User", back_populates="detected_subscriptions")


