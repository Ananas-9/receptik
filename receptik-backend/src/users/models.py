from typing import TYPE_CHECKING, List, Optional

from sqlmodel import Field, Relationship
from src.db import Base

if TYPE_CHECKING:
    from src.recepts.models import CommentRecept, Ingredient, LikeRecept, Recept


class User(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    email: str = Field(unique=True, index=True)
    password: str
    description: Optional[str] = None
    avatar: Optional[str] = None

    recipes: List["Recept"] = Relationship(back_populates="author", cascade_delete=True)
    likes: List["LikeRecept"] = Relationship(back_populates="user", cascade_delete=True)
    comments: List["CommentRecept"] = Relationship(
        back_populates="user", cascade_delete=True
    )
    ingredients: List["Ingredient"] = Relationship(
        back_populates="author", cascade_delete=True
    )
