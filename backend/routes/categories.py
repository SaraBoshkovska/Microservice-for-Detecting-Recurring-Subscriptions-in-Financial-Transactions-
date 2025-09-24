from backend.models import schemas, database

from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi import APIRouter
from uuid import UUID
from sqlalchemy import select

from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("/", response_model=list[schemas.Category])
async def get_categories(db: Annotated[AsyncSession, Depends(database.get_db)]):
    result = await db.execute(select(database.Category))
    return result.scalars().all()

@router.post("/create_category", response_model=schemas.Category)
async def create_category(
    category: schemas.CategoryCreate,
    db: Annotated[AsyncSession, Depends(database.get_db)],
):
    new_cat = database.Category(name_category=category.name_category)
    db.add(new_cat)
    db.commit()
    db.refresh(new_cat)
    return new_cat


