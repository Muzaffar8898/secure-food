from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.auth import get_current_user, require_group
from app.database import get_db
from app.models import Order
from app.schemas import OrderCreate, OrderRead

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    # The owner identity comes from the verified Cognito token, never request JSON.
    order = Order(id=str(uuid4()), owner_sub=user["sub"], restaurant_id=payload.restaurant_id,
                  item_name=payload.item_name, quantity=payload.quantity, status="PLACED")
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

@router.get("", response_model=list[OrderRead])
def list_my_orders(user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    stmt = select(Order).where(Order.owner_sub == user["sub"]).order_by(Order.created_at.desc())
    return db.scalars(stmt).all()

@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: str, user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    # Query by both resource ID and authenticated owner to prevent BOLA/IDOR.
    stmt = select(Order).where(Order.id == order_id, Order.owner_sub == user["sub"])
    order = db.scalar(stmt)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.patch("/{order_id}/status", response_model=OrderRead)
def admin_update_order_status(order_id: str, new_status: str,
    user: dict = Depends(require_group("platform_admin")), db: Session = Depends(get_db)):
    allowed = {"PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED", "CANCELLED"}
    if new_status not in allowed:
        raise HTTPException(status_code=422, detail="Unsupported order status")
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    order.status = new_status
    db.commit()
    db.refresh(order)
    return order
