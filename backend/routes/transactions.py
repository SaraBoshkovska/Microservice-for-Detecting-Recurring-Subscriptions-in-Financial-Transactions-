from fastapi import APIRouter, Depends, HTTPException
from fastapi_users import FastAPIUsers

from datetime import date

from uuid import UUID

from backend.auth.usermanager import get_user_manager, auth_backend
from backend.models import database, schemas
from backend.auth.dependencies import current_active_user

from typing import Annotated,List

from sqlalchemy import extract, func, select
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("/", response_model=schemas.TransactionRead)
async def create_transaction(
    tx_in: schemas.TransactionCreate,
    db: AsyncSession = Depends(database.get_db),
    user = Depends(current_active_user),
):
  
    new_tx = database.Transaction(
        user_id=user.id,
        subscription_id=tx_in.subscription_id,
        amount=tx_in.amount,
        currency=tx_in.currency,
        transaction_date=tx_in.transaction_date,
    )

    db.add(new_tx)
    await db.commit()       
    await db.refresh(new_tx) 
    return new_tx


@router.get("/all", response_model=List[schemas.TransactionRead])
async def get_all_transactions(
    db: AsyncSession = Depends(database.get_db),
    user: database.User = Depends(current_active_user)
):
    stmt = select(database.Transaction).where(database.Transaction.user_id == user.id)

    result = await db.execute(stmt)

    txns = result.scalars().all()
    return txns

@router.get("/monthly-summary", response_model=List[schemas.SummaryMonth])
async def monthly_summary(
    db: AsyncSession = Depends(database.get_db),
    user: database.User = Depends(current_active_user)
):
    current_year = date.today().year

    """extract("month", ) ova e SQL funkcija za da dojdeme do brojot na mesecot(1-12) od transaction_date kolonata.
    So ova se kreira kolona vo nasiot rezultat narecen month. Dodeka so func.sum se sobiraat site vrednosti od cenite na
    kupenite pretplati i gi grupira zaedno i gi narekuva total_amount (kolona). Potoa gi filtrira redovite po momentalniot user
    koj e najaven (za da gi vrati samo negovite transakcii) za momentalnata godina vo koja se naogja (gi ignorira preth godini).
    Potoa gi grupira site transakcii po mesec (kolonata koja ja sozdadovme) i gi podreduva redovite vo rastecki redosled (od januari do dekemvri)  """
    stmt = (
        select(
            extract("month", database.Transaction.transaction_date).label("month"),
            func.sum(database.Transaction.amount).label("total_amount"),
        )
        .where(
            database.Transaction.user_id == user.id,
            extract("year", database.Transaction.transaction_date) == current_year,
        )
        .group_by("month")
        .order_by("month")
    )

    result = await db.execute(stmt)
    rows = result.all()
    return [{"month": int(m), "total_amount": float(t)} for m, t in rows]


@router.get("/yearly-summary", response_model=List[schemas.SummaryYear])
async def yearly_summary(
    db: AsyncSession = Depends(database.get_db),
    user=Depends(current_active_user),
):
   
    stmt = (
        select(
            extract("year", database.Transaction.transaction_date).label("year"),
            func.sum(database.Transaction.amount).label("total_amount"),
        )
        .where(database.Transaction.user_id == user.id)
        .group_by("year")
        .order_by("year")
    )

    result = await db.execute(stmt)
    rows = result.all()
    return [{"year": int(y), "total_amount": float(t)} for y, t in rows]

@router.get("/{id}")
async def view_transaction(
    id: UUID,
    db: Annotated[Session, Depends(database.get_db)],
    user: database.User = Depends(current_active_user)
): 
    try:
    
        transaction_query = db.query(database.Transaction).filter_by(id=id, user_id=user.id).first()
    except:
        raise HTTPException(status_code=404, detail ="Transaction not found")

    return transaction_query
    

@router.delete("/delete/{id}")
async def delete_transaction(
    id: UUID,
    db: Annotated[Session, Depends(database.get_db)],
    user: database.User = Depends(current_active_user)
): 
    try:
         transaction_query = db.query(database.Transaction).filter_by(id=id, user_id=user.id).first()

    except:
         raise HTTPException(status_code=404, detail ="Transaction not found")
    
    db.delete(transaction_query)
    db.commit()
    return {"detail": "Transaction deleted"}


