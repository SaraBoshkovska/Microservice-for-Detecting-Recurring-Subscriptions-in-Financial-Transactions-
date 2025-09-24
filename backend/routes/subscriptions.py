from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.models import database, schemas
from backend.models.database import get_db

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])

"""response_model kazuva deka FastAPI od ovoj endpoint ke vrati lista od Sub objekti, pri sto ke proveri dali
podatocite koi se vrakaat so ovaa get funkcija se od ist tip kako sto imame vo pydantic models. Ako vrati podatoci
sto ne se od ist tip, togas kazuva deka postoi greska i ne vrakja losi podatoci do korisnikot. A isto taka samo polinjata
koi se vkluceni vo Subscription pydantic shemata se vrakaat kako podatoci, za da ne vrati senzitivni podatoci """
@router.get(
    "/",
    response_model=list[schemas.Subscription],
    summary="List all subscriptions",
)
async def list_subscriptions(
    db: AsyncSession = Depends(get_db),
):
    """select(database.Subscription) kazuvame deka sakame da napravime select everything from subscriptions tabelata
    odnosno site subscriptions objekti fo databazata
    So selectinload mu kazuvame na SQLAlchemy deka koga ke gi loadira subscriptions, isto taka da gi pre-fetchne nivnite kategorii vo edno query.
    Namesto da se napravat 101 queries, so selectinload imame 2 queries edna za subs druga za site nivni kategorii"""
    stmt = (
       
        select(database.Subscriptions)
        .options(
            selectinload(database.Subscriptions.categories)
        )
    )
    result = await db.execute(stmt)
    """subs e sega lista od SQLAlchemy model objekti odnosno isntanci od nasata Subsriptions klasa. Pa so se response_model gore
    FastAPI nema da vrati raw SWLAlchemy objekti direktno. Namesto toa, FastAPI koristi Pydantic za da gi validira podatocite i da 
    gi pretvori vo json format. So pomos na orm_mode=True vo shemata na Subscriptions, kazuva na Pydantic da gi procita atributite i da
     gi mapira vo shemata odnosno da gi konvertira vo JSON format.
      React ne razbira SQLAlchemy objekti.. ocekuva JSON da se vrati od API-to, pa procedurata odi:
    FastAPI funkcijata podatocite se baraat vo SQLAlchemy ORM klasata, pa se prakaat na Pydantic za da vidi dali podatocite se od tipot
     koj sto se bara i da gi konvertira vo JSON format pa tie podatoci da se ispratat do frontend """
    subs = result.scalars().all()
    """Koga vrakame """
    return subs


@router.post(
    "/",
    response_model=schemas.Subscription,
    status_code=status.HTTP_201_CREATED,
)
async def add_subscription(
    subs_in: schemas.Subscription,
    db: AsyncSession = Depends(get_db),
):
    # instantiate
    new = database.Subscriptions(
        name_subscription=subs_in.name,
        payment=subs_in.payment,
        currency=subs_in.currency,
    )
    # attach categories
    """Bidejki sakame poveke kategorii, gi loadirame site kategorii prateni po nivnoto ID. Vo schemas.Subcriptions ima pole
     categories koe e lista od kategorii, taka sto gi lista site kategorii sto bile isprateni od frontend.
    Pravi query za toa, se izvrsuva i vraka objekt ako ima takva kategorija. I se sozdava linkot megju subs i kategorijata vo  
    релационата табела."""
    for cat in subs_in.categories:
        # load each Category by its id
        stmt = select(database.Category).where(database.Category.id == cat.id)
        r = await db.execute(stmt)
        c = r.scalar_one_or_none()
        if not c:
            raise HTTPException(404, f"Category {cat.id} not found")
        new.categories.append(c)

    db.add(new)
    await db.commit()
    await db.refresh(new)
    return new


@router.get(
    "/{id}",
    response_model=schemas.Subscription,
    summary="Get a single subscription",
)
async def get_subscription(
    id: UUID,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(database.Subscriptions).where(database.Subscriptions.id == id)
    r = await db.execute(stmt)
    sub = r.scalar_one_or_none()
    if not sub:
        raise HTTPException(404, "Subscription not found")
    return sub


@router.put(
    "/{id}",
    response_model=schemas.Subscription,
    summary="Update a subscription",
)
async def update_subscription(
    id: UUID,
    subs_in: schemas.Subscription,
    db: AsyncSession = Depends(get_db),
):
    # fetch
    stmt = select(database.Subscriptions).where(database.Subscriptions.id == id)
    r = await db.execute(stmt)
    sub = r.scalar_one_or_none()
    if not sub:
        raise HTTPException(404, "Subscription not found")

    # update fields
    sub.name_subscription = subs_in.name
    sub.payment = subs_in.payment
    sub.currency = subs_in.currency

    # reset categories
    sub.categories.clear()
    for cat in subs_in.categories:
        stmt = select(database.Category).where(database.Category.id == cat.id)
        r = await db.execute(stmt)
        c = r.scalar_one_or_none()
        if not c:
            raise HTTPException(404, f"Category {cat.id} not found")
        sub.categories.append(c)

    await db.commit()
    await db.refresh(sub)
    return sub


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a subscription",
)
async def delete_subscription(
    id: UUID,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(database.Subscriptions).where(database.Subscriptions.id == id)
    r = await db.execute(stmt)
    sub = r.scalar_one_or_none()
    if not sub:
        raise HTTPException(404, "Subscription not found")
    await db.delete(sub)
    await db.commit()
    return

