from __future__ import annotations
from pydantic import BaseModel, EmailStr, Field
from pydantic import BaseModel, Field
from datetime import date


class UserCreate(BaseModel):
    name: str = Field(min_length=3, max_length=50)
    surname: str = Field(min_length=3, max_length=50)
    email: EmailStr
    age: int | None = Field(default=None, ge=1, le=100)
    password: str = Field(min_length=6, max_length=20)


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    age: int | None = None
    password: str

    model_config = {"from_attributes": True}


class PostCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    content: str = Field(min_length=10, max_length=1000)
    date: date


class PostOut(BaseModel):
    id: int
    title: str
    content: str
    date: date

    model_config = {"from_attributes": True}
