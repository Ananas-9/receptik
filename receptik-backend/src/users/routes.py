from fastapi import APIRouter, File, UploadFile, Form
from fastapi.params import Depends
from sqlalchemy.sql.annotation import Annotated

from src.users.dependencies import get_auth_service, get_current_user
from src.users.models import User
from src.users.schemas import AuthForm, UserCreate, UserCreated, Token
from fastapi.security import OAuth2PasswordRequestForm
from typing import Optional

router = APIRouter()

@router.post("/user/auth", response_model=Token)
async def auth_user(form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service=Depends(get_auth_service)
):
    auth_form = AuthForm(email=form_data.username, password=form_data.password)
    return await auth_service.auth_user(auth_form)

@router.post("/user/register", response_model=UserCreated)
async def register_user(register_form: UserCreate = Depends(UserCreate.as_form), avatar: Optional[UploadFile] = File(None), auth_service=Depends(get_auth_service)):
    return await auth_service.create_user(register_form, avatar)

@router.get("/user/me", response_model=UserCreated)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/user/me", response_model=Token)
async def edit_user_me(description: Optional[str]=Form(None), avatar: Optional[UploadFile] = File(None), current_user: User = Depends(get_current_user), auth_service=Depends(get_auth_service)):
    return await auth_service.edit_user(current_user, description, avatar)