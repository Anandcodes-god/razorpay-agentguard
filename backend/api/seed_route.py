from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import settings
from backend.database import get_db
from backend.models import Agent
from backend.seed.seed_data import (
    seed_agents,
    seed_intent_contracts,
    seed_transaction_history,
    seed_all,
)

router = APIRouter(tags=["Setup"])


@router.post("/demo/seed", summary="Initialize demo fixtures without deleting existing records")
async def seed_demo_database(db: AsyncSession = Depends(get_db)):
    """Initialize fixed demo fixtures once; this endpoint never resets or deletes data."""
    if not settings.demo_mode:
        raise HTTPException(status_code=404, detail="Demo mode is disabled")

    existing = await db.execute(select(Agent.id).limit(1))
    if existing.scalar_one_or_none():
        return {"message": "Demo data is already initialized", "initialized": False}

    await seed_agents(db)
    await seed_intent_contracts(db)
    await seed_transaction_history(db)
    await db.commit()
    return {"message": "Demo data initialized successfully", "initialized": True}


@router.post("/seed", summary="Reset and seed development database")
async def seed_database(db: AsyncSession = Depends(get_db)):
    """Destructive development-only reset; disabled in public demo mode."""
    if not settings.debug or settings.demo_mode:
        raise HTTPException(status_code=404, detail="Database reset is disabled")
    await seed_all(db)
    return {"message": "Database seeded successfully"}
