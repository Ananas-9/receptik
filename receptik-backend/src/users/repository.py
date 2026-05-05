from typing import Optional

from sqlmodel import select

from src.users.models import User


class UserRepository:
    def __init__(self, session):
        self.session = session

    async def get_user_by_email(self, email: str) -> User | None:
        statement = (
            select(User)
            .where(User.email == email)
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def get_user_by_username(self, username: str) -> User | None:
        statement = (
            select(User)
            .where(User.username == username)
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def create_user(self, user: User):
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def update_user(self, user: User, description:Optional[str]=None, avatar:Optional[str]=None):
        if description is not None:
            user.description = description
        if avatar is not None:
            user.avatar = avatar
        self.session.add(user)
        await self.session.commit()
        return user