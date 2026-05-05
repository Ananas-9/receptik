from typing import Optional

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from src.db import get_session
from src.users.repository import UserRepository
from src.users.services import AuthService
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="user/auth")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="user/auth", auto_error=False)


def get_user_repo(session=Depends(get_session)):
    return UserRepository(session)

def get_auth_service(user_repo=Depends(get_user_repo)):
    return AuthService(user_repo)

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    auth_service=Depends(get_auth_service)
):
    user = await auth_service.get_user_from_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user

async def get_optional_current_user(
    token: Optional[str] = Depends(oauth2_scheme_optional),
    auth_service = Depends(get_auth_service)
):
    if not token:
        return None
    try:
        user = await auth_service.get_user_from_token(token)
        return user
    except:
        return None