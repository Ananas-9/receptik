from typing import Optional

from fastapi import Form
from pydantic import BaseModel, EmailStr


class AuthForm(BaseModel):
    email: str
    password: str

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    description: Optional[str]

    @classmethod
    def as_form(
            cls,
            username: str = Form(...),
            email: str = Form(...),
            password: str = Form(...),
            description: Optional[str] = Form(None)
    ):
        return cls(username=username, email=email, password=password, description=description)

class UserCreated(BaseModel):
    username: str
    email: str
    avatar: Optional[str]

class TokenData(BaseModel):
    username: str
    email: str
    avatar: Optional[str] = None
    description: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str