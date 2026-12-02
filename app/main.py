
from fastapi import (
    FastAPI, Depends, HTTPException, status
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

import jwt

from app.database import get_db
from app.models import User, Order
from app.schemas import (
    RegisterRequest, LoginRequest, UserResponse,
    OrderCreate, OrderResponse, TokenResponse
)
from app.security import (
    hash_password, verify_password,
    create_access_token, decode_access_token
)

app = FastAPI(
    title="SECURE-FOOD API",
    version="1.0.0"
)

bearer = HTTPBearer(auto_error=False)


@app.get("/health/live")
def liveness():
    return {"status": "alive"}


@app.get("/health/ready")
def readiness(db: Session = Depends(get_db)):
    from sqlalchemy import text
    db.execute(text("SELECT 1"))
    return {"status": "ready"}


@app.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    email = request.email.lower()

    existing = db.query(User).filter(
        User.email == email
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user = User(
        email=email,
        password_hash=hash_password(request.password),
        role="customer"
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return user


@app.post("/auth/login", response_model=TokenResponse)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == request.email.lower()
    ).first()

    if not user or not verify_password(
        request.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer"
    }


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db)
):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        payload = decode_access_token(
            credentials.credentials
        )

        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User no longer exists"
        )

    return user


def require_admin(
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Administrator access required"
        )

    return current_user


@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=201
)
def create_order(
    request: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = Order(
        customer_id=current_user.id,
        restaurant_id=request.restaurant_id,
        item_name=request.item_name,
        quantity=request.quantity,
        status="PLACED"
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    return order


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.get(Order, order_id)

    if order is None or (
        current_user.role != "admin"
        and order.customer_id != current_user.id
    ):
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


@app.get(
    "/admin/orders",
    response_model=list[OrderResponse]
)
def list_all_orders(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    return db.query(Order).all()


@app.patch("/admin/orders/{order_id}/status")
def update_order_status(
    order_id: int,
    new_status: str,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    allowed = {"ACCEPTED", "PREPARING", "DELIVERED", "CANCELLED"}

    if new_status not in allowed:
        raise HTTPException(
            status_code=422,
            detail="Invalid order status"
        )

    order = db.get(Order, order_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    order.status = new_status
    db.commit()

    return {"message": "Order status updated"}
