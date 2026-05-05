import math
import os
import shutil
import uuid
from pathlib import Path
from typing import Optional

from fastapi import HTTPException, UploadFile, status
from pydantic import BaseModel
from src.config import settings
from src.recepts.models import Ingredient, Recept
from src.recepts.schema import (
    IngredientCreate,
    ReceptCreate,
    ReceptDetail,
    ReceptPaginated,
)
from src.users.models import User


class ReceptsService:
    def __init__(self, repo, user_repo, es_repo):
        self.repo = repo
        self.user_repo = user_repo
        self.es_repo = es_repo

    async def get_all(self, page: int = 1):
        recepts = await self.repo.get_all(offset=(page - 1) * 10)
        return recepts

    async def get_user_recepts(self, user: User, page: int = 1):
        return await self.repo.get_user_recepts(user_id=user.id, offset=(page - 1) * 10)

    async def get_username_recepts(self, username: str, page: int = 1):
        try:
            user = await self.user_repo.get_user_by_username(username)
        except:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Користувача не знайдено"
            )
        user = await self.user_repo.get_user_by_username(username)
        return await self.repo.get_user_recepts(user_id=user.id, offset=(page - 1) * 10)

    async def search(
        self,
        page: int = 1,
        search_name=None,
        min_kcal=None,
        max_kcal=None,
        min_protein=None,
        max_protein=None,
        min_fat=None,
        max_fat=None,
        min_carbs=None,
        max_carbs=None,
    ):
        query = {"bool": {"must": [], "filter": []}}
        search_name = search_name.strip() if search_name else None

        if search_name:
            query["bool"]["must"].append(
                {
                    "multi_match": {
                        "query": search_name,
                        "fields": ["title^2", "ingredients", "author"],
                        "fuzziness": "AUTO",
                    }
                }
            )
        else:
            query["bool"]["must"].append({"match_all": {}})
        nutrient_limits = {
            "nutrients.kcal": (min_kcal, max_kcal),
            "nutrients.protein": (min_protein, max_protein),
            "nutrients.fat": (min_fat, max_fat),
            "nutrients.carbs": (min_carbs, max_carbs),
        }
        for field, (low, high) in nutrient_limits.items():
            if low is not None or high is not None:
                r = {}
                if low is not None:
                    r["gte"] = int(low or 0)
                if high is not None:
                    r["lte"] = int(high)
                query["bool"]["filter"].append({"range": {field: r}})
        search = await self.es_repo.search(query=query, page=page)
        items = [i["_source"] for i in search["hits"]["hits"]]
        total = search["hits"]["total"]["value"]
        return ReceptPaginated(
            items=items,
            current_page=page,
            per_page=10,
            total_pages=math.ceil(total / 10),
        )

    async def get_with_id(self, recept_id: int, user: User | None):
        recept = await self.repo.get_by_id(recept_id)
        if not recept:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Рецепт з id {recept_id} не знайдено",
            )
        result = ReceptDetail.validate(recept)
        if not user is None:
            result.is_liked = await self.repo.if_liked(recept_id, user.id)
        return result

    async def create(
        self, recept_data: ReceptCreate, image: Optional[UploadFile], current_user: User
    ):
        unique_filename = None
        if image:
            suffix = Path(image.filename).suffix
            unique_filename = f"{uuid.uuid4()}{suffix}"
            media_path = Path(settings.MEDIA_FOLDER)
            file_path = media_path / unique_filename
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(image.file, buffer)
        data = recept_data.model_dump(exclude={"ingredients"})
        recept_obj = Recept(
            title=recept_data.title,
            text=recept_data.text,
            user_id=current_user.id,
            image=None
            if unique_filename is None
            else f"{settings.BACKEND_URL}/media/{unique_filename}",
        )
        recept = await self.repo.create(
            recept_obj, ingredients_data=recept_data.ingredients
        )
        document_data = {
            "id": recept.id,
            "title": recept.title,
            "author": current_user.username,
            "image": recept.image,
            "total_likes": 0,
            "total_comments": 0,
            "ingredients": [i.ingredient.name for i in recept.ingredients],
            "nutrients": {
                "kcal": recept.total_nutrients["kcal"],
                "protein": recept.total_nutrients["protein"],
                "fat": recept.total_nutrients["fat"],
                "carbs": recept.total_nutrients["carbs"],
            },
        }
        await self.es_repo.create(document_id=recept.id, document_data=document_data)
        return recept

    async def set_like(self, recept_id: int, user: User):
        like = await self.repo.set_like(recept_id, user.id)
        total_likes = await self.repo.like_count(recept_id)
        await self.es_repo.update(
            recept_id, {"total_likes": await self.repo.like_count(recept_id)}
        )
        return like

    async def delete_like(self, recept_id: int, user: User):
        like = await self.repo.delete_like(recept_id, user.id)
        await self.es_repo.update(
            recept_id, {"total_likes": await self.repo.like_count(recept_id)}
        )
        return like

    async def set_comment(
        self, recept_id: int, current_user: User, text: str, answer_id: int | None
    ):
        if text.strip() == "":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Comment is required"
            )
        comment = await self.repo.set_comment(
            recept_id, current_user.id, text, answer_id
        )
        total_comments = await self.repo.comment_count(recept_id)
        await self.es_repo.update(recept_id, {"total_comments": total_comments})
        return comment

    async def get_comments(self, recept_id: int, page: int = 1):
        comments = await self.repo.get_comments(recept_id, offset=(page - 1) * 10)
        return comments

    async def delete_comment(self, recept_id: int, comment_id: int, current_user: User):
        comment = await self.repo.delete_comment(current_user.id, comment_id)
        total_comments = await self.repo.comment_count(recept_id)
        await self.es_repo.update(recept_id, {"total_comments": total_comments})
        return comment

    async def delete_recept(self, recept_id: int, current_user: User):
        recept = await self.repo.get_by_id(recept_id)

        if not recept:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Рецепт з id {recept_id} не знайдено, видалення неможливе",
            )
        if not recept.user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Ви не можете видаляти цей рецепт!",
            )
        if recept.image:
            file_name = recept.image.split("/")[-1]
            os.remove(f"{settings.MEDIA_FOLDER}/{file_name}")
        await self.repo.delete(recept)
        await self.es_repo.delete(recept_id)
        return {"message": "Рецепт успішно видалено"}

    async def get_my_likes(self, user: User, page: int = 1):
        return await self.repo.get_user_liked_recepts(user.id, offset=(page - 1) * 10)


class IngredientsService:
    def __init__(self, repo, es_repo):
        self.repo = repo
        self.es_repo = es_repo

    async def get_with_name(self, name: str):
        search_res = await self.es_repo.search_by_name(name)
        return [i["_source"] for i in search_res["hits"]["hits"]]

    async def get_all(self):
        return await self.repo.get_all()

    async def create(self, ingredient: IngredientCreate, current_user: User):
        ingredient = await self.repo.create(
            Ingredient(**ingredient.dict(), user_id=current_user.id)
        )
        document_data = ingredient.dict()
        await self.es_repo.create(
            document_id=ingredient.id, document_data=document_data
        )
        return ingredient

    async def delete_ingredient(self, ingredient_id: int, current_user: User):
        ingredient = await self.repo.get_by_id(ingredient_id)
        if not ingredient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Інгредієнт з id {ingredient_id} не знайдено, видалення неможливе",
            )
        if not ingredient.user_id == current_user.id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Ви не можете видаляти цей інградієнт!",
            )
        await self.repo.delete(ingredient)
        await self.es_repo.delete(ingredient_id)
        return {"message": "Інгредієнт успішно видалено"}
