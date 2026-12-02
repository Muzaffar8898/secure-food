
from pydantic import BaseModel, EmailStr, Field, ConfigDict

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: str

    model_config = ConfigDict(from_attributes=True)

class OrderCreate(BaseModel):
    restaurant_id: str = Field(min_length=1, max_length=100)
    item_name: str = Field(min_length=1, max_length=200)
    quantity: int = Field(gt=0, le=20)

class OrderResponse(BaseModel):
    id: int
    customer_id: int
    restaurant_id: str
    item_name: str
    quantity: int
    status: str

    model_config = ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
