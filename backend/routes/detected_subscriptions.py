from fastapi import APIRouter, Depends, HTTPException

from uuid import UUID
from backend.auth.dependencies import current_active_user
from backend.models import database, schemas

from typing import Annotated, List


from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select, and_

from collections import defaultdict

router = APIRouter()



@router.get("/detected-subscriptions", response_model=List[schemas.DetectedSubscription])
async def detect_subscriptions(
    db: Annotated[AsyncSession, Depends(database.get_db)],
    user: database.User = Depends(current_active_user)
):
    """Se pravi query za da gi zememe samo Transaction redovite na odr5edeniot user. A potoa gi sortirame
     najprvo po pretplati, pa po data koga se napravila transakcijata za sekoja od pretplatite """
    result = await db.execute(
        select(database.Transaction)
        .where(database.Transaction.user_id == user.id)
        .order_by(database.Transaction.subscription_id, database.Transaction.transaction_date)
    )
    txns = result.scalars().all()

    """Potoa gi stavame site transakcii vo buckets, eden bucket po subscription (znaci pravime dictionary
    kade klucot e id-to na sunscription, a transakciite kako lista od vrednostu). Odnosno Stavame Netflx transakcii vo edna lista,
    Spotify transakcii vo druga itn."""
    groups: dict[UUID, list[database.Transaction]] = defaultdict(list)
    for t in txns:
        if t.subscription_id:
            groups[t.subscription_id].append(t)

    """Gledame dali ima samo eden subscription, ako ima samo eden togas znaci ne e povtorliva pretplata"""
    detected = []
    for sub_id, tlist in groups.items():
        if len(tlist) < 2:
            continue
        """vo listata od transakcii za odredena pretplata, ja odreduvame razlikata megju prvata transakcija i slednata posle taa,
        odnosno datumte megju ednata i drugata i ako se raboti za 27 do 33 dena togas stanuva zbor za mesecna povtorliva pretplata"""
        gaps = [
            (tlist[i].transaction_date - tlist[i-1].transaction_date).days
            for i in range(1, len(tlist))
        ]
        avg_gap = sum(gaps) / len(gaps)

        """pred da se vnese kako povotrliva pretplata, prvo se gleda dali taa pretplata (za odredenata firma) postoi kako zapis,
        so cel da se izbegnat duplikati. Ako postoi, togas se preskoknuva, ako ne postoi togas se kreira vo tabelata DetectedSubscription
        kako nov zapis."""
        if 27 <= avg_gap <= 33:
        
            existing_stmt = select(database.DetectedSubscription).where(
                and_(
                    database.DetectedSubscription.user_id == user.id,
                    database.DetectedSubscription.subscription_id == sub_id
                )
            )
            existing = (await db.execute(existing_stmt)).scalars().first()
            if existing:
                continue

            subscription = await db.get(database.Subscriptions, sub_id)
           
            new_det = database.DetectedSubscription(
                user_id         = user.id,
                subscription_id = sub_id,
                amount          = tlist[0].amount,
                currency        = tlist[0].currency,
                frequency       = "monthly",
                first_seen      = tlist[0].transaction_date,
                last_seen       = tlist[-1].transaction_date,
            )
            db.add(new_det)
            detected.append(new_det)

    await db.commit()
    stmt = (
        select(database.DetectedSubscription)
        .where(database.DetectedSubscription.user_id == user.id)
        .options(
            selectinload(database.DetectedSubscription.subscription)  # eager-load FK
        )
    )
    result = await db.execute(stmt)
    all_detected = result.scalars().all()

    return all_detected
