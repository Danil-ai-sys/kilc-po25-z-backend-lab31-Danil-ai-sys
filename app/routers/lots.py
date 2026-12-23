from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.security import get_current_user
from app.database import get_db
from app.models import Lot, User
from app.schemas import LotIn, LotOut, LotPatch, lot_out

router = APIRouter(prefix="/lots", tags=["lots"])


def find_lot(db: Session, lot_id: int) -> Lot:
    lot = db.get(Lot, lot_id)
    if lot is None:
        raise HTTPException(404, "Lot not found")
    return lot


@router.post("", status_code=201, response_model=LotOut)
def create_lot(body: LotIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    lot = Lot(title=body.title, start_price=body.start_price, owner=user)
    db.add(lot)
    db.commit()
    db.refresh(lot)
    return lot_out(lot)


@router.get("", response_model=list[LotOut])
def list_lots(
    q: Annotated[str | None, Query(min_length=1, max_length=50)] = None,
    after: Annotated[int | None, Query(ge=0)] = None,
    limit: int = Query(20, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    stmt = select(Lot).options(selectinload(Lot.owner))
    if q is not None:
        stmt = stmt.where(Lot.title.icontains(q, autoescape=True))
    if after is not None:
        stmt = stmt.where(Lot.id > after)
    stmt = stmt.order_by(Lot.id).limit(limit).offset(offset)
    return [lot_out(lot) for lot in db.scalars(stmt)]


@router.get("/{lot_id}", response_model=LotOut)
def get_lot(lot_id: int, db: Session = Depends(get_db)):
    return lot_out(find_lot(db, lot_id))


@router.patch("/{lot_id}", response_model=LotOut)
def change_lot(
    lot_id: int,
    body: LotPatch,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lot = find_lot(db, lot_id)
    if lot.owner_id != user.id:
        raise HTTPException(403, "This is not your lot")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(lot, field, value)
    db.commit()
    db.refresh(lot)
    return lot_out(lot)


@router.delete("/{lot_id}", status_code=204)
def delete_lot(lot_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    lot = find_lot(db, lot_id)
    if lot.owner_id != user.id and user.role != "admin":
        raise HTTPException(403, "This is not your lot")
    db.delete(lot)
    db.commit()
