import json
from typing import Any, Dict, List, Optional

from fastapi import Form
from pydantic import BaseModel, ConfigDict, field_validator, model_validator


class IngredientAmount(BaseModel):
    id: int
    amount: float


class ReceptList(BaseModel):
    id: int
    title: str
    image: Optional[str]
    ingredients: List[str]
    total_likes: int
    total_comments: int

    model_config = {"from_attributes": True}

    @field_validator("ingredients", mode="before")
    @classmethod
    def flatten_ingredients(cls, data):
        if isinstance(data, list) and len(data) > 0 and not isinstance(data[0], str):
            data = [i.ingredient.name for i in data]
        return data


class ReceptPaginated(BaseModel):
    items: List[ReceptList]
    current_page: int
    per_page: int
    total_pages: int


class CommentUser(BaseModel):
    id: int
    username: str
    avatar: Optional[str]

    model_config = ConfigDict(from_attributes=True)


class CommentList(BaseModel):
    id: int
    text: str
    user: CommentUser
    replies: List["CommentList"] = []

    model_config = ConfigDict(from_attributes=True)


class CommentsPaginated(BaseModel):
    items: List[CommentList]
    current_page: int
    per_page: int
    total_pages: int

    model_config = ConfigDict(from_attributes=True)


class ReceptCreate(BaseModel):
    title: str
    text: str
    ingredients: List[IngredientAmount]

    @classmethod
    def as_form(
        cls,
        title: str = Form(...),
        text: str = Form(...),
        ingredients: str = Form(...),
    ):
        try:
            ingredients_list = json.loads(ingredients)
        except json.JSONDecodeError:
            ingredients_list = []
        try:
            fixed_text = json.loads(f'"{text}"')
        except Exception:
            fixed_text = text
        return cls(title=title, text=fixed_text, ingredients=ingredients_list)


class IngredientInRecept(BaseModel):
    name: str


class IngredientCreate(BaseModel):
    name: str
    fat: float
    protein: float
    carbs: float
    kcal: float


class IngredientWithAmount(BaseModel):
    name: str
    amount: float
    # kcal: float


class Nutrients(BaseModel):
    kcal: int
    protein: int
    fat: int
    carbs: int


class ReceptUser(BaseModel):
    username: str
    avatar: Optional[str]
    model_config = {"from_attributes": True}


class ReceptDetail(BaseModel):
    id: int
    title: str
    text: str
    ingredients: List[IngredientWithAmount]
    is_liked: Optional[bool] = None
    total_likes: int
    total_nutrients: Nutrients
    image: Optional[str]
    author: ReceptUser
    model_config = {"from_attributes": True}

    @field_validator("ingredients", mode="before")
    @classmethod
    def transform_ingredients(cls, v, info):
        if isinstance(v, list):
            return [
                {
                    "name": link.ingredient.name,
                    "amount": link.amount,
                    #'"kcal": link.ingredient.kcal
                }
                for link in v
                if hasattr(link, "ingredient")
            ]
        return v


class CommentCreate(BaseModel):
    text: str
    answer_id: Optional[int] = None


class CommentCreated(BaseModel):
    text: str
    answer_id: Optional[int] = None
    recept_id: int
    user_id: int


class LikeCreated(BaseModel):
    user_id: int
    recept_id: int


class IngredientList(BaseModel):
    id: int
    name: str
    fat: float
    protein: float
    carbs: float
    kcal: float
