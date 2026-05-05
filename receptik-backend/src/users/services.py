import os
import shutil
import uuid
from pathlib import Path
from typing import Optional

import jwt
from fastapi import HTTPException, status, UploadFile, File
from pwdlib import PasswordHash

from src.users.models import User
from src.users.repository import UserRepository
from src.users.schemas import AuthForm, TokenData, Token, UserCreate
from src.config import settings
from jwt.exceptions import InvalidTokenError


class AuthService:
    def __init__(self, user_repo: UserRepository):
        self.password_hash = PasswordHash.recommended()
        self.user_repo = user_repo

    async def auth_user(self, auth_user: AuthForm):
        user = await self.user_repo.get_user_by_email(auth_user.email)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        if self.password_hash.verify(auth_user.password, user.password):
            to_encode = TokenData(username=user.username, email=user.email, avatar=user.avatar, description=user.description)
            access_token = jwt.encode(to_encode.dict(), settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
            return Token(access_token=access_token, token_type="bearer")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    async def create_user(self, form: UserCreate, avatar: Optional[UploadFile] = File(None)):
        unique_filename = None
        if avatar:
            suffix = Path(avatar.filename).suffix
            unique_filename = f"{uuid.uuid4()}{suffix}"
            media_path = Path(settings.MEDIA_FOLDER)
            file_path = media_path / unique_filename
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(avatar.file, buffer)
        user = User(
            **form.dict(),
            avatar=None if unique_filename is None else f"{settings.BACKEND_URL}/media/{unique_filename}"
        )
        user.password = self.password_hash.hash(form.password)
        return await self.user_repo.create_user(user)

    async def get_user_from_token(self, token: str):
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )
            email: str = payload.get("email")
            if email is None:
                raise credentials_exception
        except InvalidTokenError:
            raise credentials_exception
        user = await self.user_repo.get_user_by_email(email)
        if user is None:
            raise credentials_exception
        return user

    async def edit_user(self, user: User, description: Optional[str]=None, avatar: Optional[UploadFile]=File(None)):
        unique_filename = None
        if avatar:
            suffix = Path(avatar.filename).suffix
            unique_filename = f"{uuid.uuid4()}{suffix}"
            media_path = Path(settings.MEDIA_FOLDER)
            file_path = media_path / unique_filename
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(avatar.file, buffer)
            if user.avatar:
                file_name = user.avatar.split("/")[-1]
                os.remove(f"{settings.MEDIA_FOLDER}/{file_name}")
        new_user = await self.user_repo.update_user(user, description, None if unique_filename is None else f"{settings.BACKEND_URL}/media/{unique_filename}")
        to_encode = TokenData(username=new_user.username, email=new_user.email, avatar=new_user.avatar,
                              description=new_user.description)
        access_token = jwt.encode(to_encode.dict(), settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        return Token(access_token=access_token, token_type="bearer")
