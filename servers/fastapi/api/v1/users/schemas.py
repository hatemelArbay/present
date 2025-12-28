from pydantic import BaseModel, EmailStr, constr
from typing import Optional
from uuid import UUID


class UserSignupRequest(BaseModel):
    email: EmailStr
    password: str
    phone_number: Optional[constr(min_length=10, max_length=15)] = None


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str


class UserResponse(BaseModel):
    id: UUID
    email: str
    phone_number: Optional[str] = None
    is_active: bool
    created_at: str
