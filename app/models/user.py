from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Literal

Role = Literal["admin", "hr_manager", "recruiter"]


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    role: Role = "recruiter"


class UserPublic(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    role: Role
    is_active: bool
    created_at: datetime


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int


class UserInDB(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    full_name: str
    email: EmailStr
    password_hash: str
    role: Role
    is_active: bool = True
    created_at: datetime
