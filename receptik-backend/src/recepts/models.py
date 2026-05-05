import math
from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlmodel import Field, Relationship
from src.db import Base

if TYPE_CHECKING:
    from src.users.models import User


class IngredientRecept(Base, table=True):
    recept_id: Optional[int] = Field(
        default=None, foreign_key="recept.id", primary_key=True, ondelete="CASCADE"
    )
    ingredient_id: Optional[int] = Field(
        default=None, foreign_key="ingredient.id", primary_key=True, ondelete="CASCADE"
    )
    amount: float = Field(default=0)
    recept: "Recept" = Relationship(
        back_populates="ingredients", sa_relationship_kwargs={"passive_deletes": True}
    )
    ingredient: "Ingredient" = Relationship(back_populates="recept_links")


class Recept(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    text: str
    created_at: datetime = Field(default_factory=datetime.now)
    image: Optional[str] = Field(default=None, nullable=True)

    user_id: int = Field(foreign_key="user.id", ondelete="CASCADE")
    author: "User" = Relationship(
        back_populates="recipes", sa_relationship_kwargs={"passive_deletes": True}
    )
    ingredients: List[IngredientRecept] = Relationship(
        back_populates="recept",
        cascade_delete=True,
        sa_relationship_kwargs={"passive_deletes": True},
    )
    likes: List["LikeRecept"] = Relationship(
        back_populates="recept", cascade_delete=True
    )
    comments: List["CommentRecept"] = Relationship(
        back_populates="recept", cascade_delete=True
    )

    @property
    def total_nutrients(self):
        totals = {"kcal": 0.0, "protein": 0.0, "fat": 0.0, "carbs": 0.0}
        for link in self.ingredients:
            ing = link.ingredient
            factor = link.amount / 100
            totals["kcal"] += ing.kcal * factor
            totals["protein"] += ing.protein * factor
            totals["fat"] += ing.fat * factor
            totals["carbs"] += ing.carbs * factor
        totals["kcal"] = math.floor(totals["kcal"])
        totals["protein"] = math.floor(totals["protein"])
        totals["fat"] = math.floor(totals["fat"])
        totals["carbs"] = math.floor(totals["carbs"])
        return totals

    @property
    def total_likes(self) -> int:
        return len(self.likes)

    @property
    def total_comments(self) -> int:
        return len(self.comments)


class LikeRecept(Base, table=True):
    recept_id: int = Field(foreign_key="recept.id", primary_key=True)
    user_id: int = Field(foreign_key="user.id", primary_key=True)

    recept: "Recept" = Relationship(
        back_populates="likes", sa_relationship_kwargs={"passive_deletes": True}
    )
    user: "User" = Relationship(
        back_populates="likes", sa_relationship_kwargs={"passive_deletes": True}
    )


class CommentRecept(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    recept_id: Optional[int] = Field(
        default=None, foreign_key="recept.id", ondelete="CASCADE"
    )
    user_id: int = Field(foreign_key="user.id", ondelete="CASCADE")
    answer_to_id: Optional[int] = Field(
        foreign_key="commentrecept.id", nullable=True, ondelete="CASCADE", default=None
    )
    text: str = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.now)

    recept: "Recept" = Relationship(
        back_populates="comments", sa_relationship_kwargs={"passive_deletes": True}
    )
    user: "User" = Relationship(
        back_populates="comments", sa_relationship_kwargs={"passive_deletes": True}
    )

    replies: List["CommentRecept"] = Relationship(
        sa_relationship_kwargs={
            "cascade": "all, delete-orphan",
            "primaryjoin": "CommentRecept.id==CommentRecept.answer_to_id",
        }
    )


class Ingredient(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    fat: float
    protein: float
    carbs: float
    kcal: float
    recept_links: List[IngredientRecept] = Relationship(
        back_populates="ingredient", cascade_delete=True
    )
    user_id: int = Field(foreign_key="user.id", ondelete="CASCADE")
    author: "User" = Relationship(back_populates="ingredients")
