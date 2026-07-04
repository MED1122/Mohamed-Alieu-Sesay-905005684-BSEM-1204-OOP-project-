"""
schemas.py
Pydantic schemas used for request validation and response serialization.
Type annotations here drive FastAPI's automatic OpenAPI/Swagger documentation.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict

from .models import RoleEnum


# ---------- Auth ----------

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None


# ---------- User ----------

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Plain text password, hashed before storage")


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None


class UserOut(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: RoleEnum
    is_active: bool
    created_at: datetime


# ---------- Comment ----------

class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)


class CommentCreate(CommentBase):
    pass


class CommentOut(CommentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    post_id: int
    owner_id: int
    created_at: datetime
    owner: Optional[UserOut] = None


# ---------- Like ----------

class LikeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    post_id: int
    created_at: datetime


class LikeCount(BaseModel):
    post_id: int
    like_count: int


# ---------- Post ----------

class PostBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    image_url: Optional[str] = Field(None, max_length=255)


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=2000)
    image_url: Optional[str] = Field(None, max_length=255)


class PostOut(PostBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime
    owner: Optional[UserOut] = None


class PostDetail(PostOut):
    """Post including nested comments and like count, used for the single-post GET endpoint."""
    comments: List[CommentOut] = []
    like_count: int = 0
