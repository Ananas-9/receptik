import math
from typing import List, Optional

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from sqlmodel import select
from src.recepts.models import (
    CommentRecept,
    Ingredient,
    IngredientRecept,
    LikeRecept,
    Recept,
)
from src.recepts.schema import (
    CommentList,
    CommentsPaginated,
    IngredientAmount,
    ReceptPaginated,
)


class ReceptsRepository:
    def __init__(self, session):
        self.session = session

    async def get_all(self, limit: int = 10, offset: int = 0) -> ReceptPaginated:
        statement = (
            select(Recept)
            .options(
                selectinload(Recept.ingredients).selectinload(
                    IngredientRecept.ingredient
                ),
                selectinload(Recept.likes),
                selectinload(Recept.comments),
            )
            .order_by(Recept.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        count_statement = select(func.count()).select_from(Recept)
        result = await self.session.execute(statement)
        total_result = await self.session.execute(count_statement)

        recepts = result.scalars().all()
        total_count = total_result.scalar() or 0
        total_pages = math.ceil(total_count / limit) if limit > 0 else 1

        return ReceptPaginated(
            items=recepts,
            current_page=(offset // limit) + 1,
            total_pages=total_pages,
            per_page=limit,
        )

    async def like_count(self, recept_id: int):
        statement = select(LikeRecept).where(LikeRecept.recept_id == recept_id)
        count_statement = select(func.count()).select_from(statement.subquery())
        total_result = await self.session.execute(count_statement)
        return total_result.scalar() or 0

    async def if_liked(self, recept_id: int, user_id: int):
        statement = select(LikeRecept).where(
            LikeRecept.recept_id == recept_id, LikeRecept.user_id == user_id
        )
        result = await self.session.execute(statement)
        if result.scalar_one_or_none():
            return True
        return False

    async def comment_count(self, recept_id: int):
        statement = select(CommentRecept).where(CommentRecept.recept_id == recept_id)
        count_statement = select(func.count()).select_from(statement.subquery())
        total_result = await self.session.execute(count_statement)
        return total_result.scalar() or 0

    async def get_user_recepts(
        self, user_id: int, limit: int = 10, offset: int = 0
    ) -> ReceptPaginated:
        statement = (
            select(Recept)
            .where(Recept.user_id == user_id)
            .options(
                selectinload(Recept.ingredients).selectinload(
                    IngredientRecept.ingredient
                ),
                selectinload(Recept.likes),
                selectinload(Recept.comments),
            )
            .order_by(Recept.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        base_query = select(Recept).where(Recept.user_id == user_id)
        count_statement = select(func.count()).select_from(base_query.subquery())
        result = await self.session.execute(statement)
        total_result = await self.session.execute(count_statement)

        recepts = result.scalars().all()
        total_count = total_result.scalar() or 0
        total_pages = math.ceil(total_count / limit) if limit > 0 else 1
        return ReceptPaginated(
            items=recepts,
            current_page=(offset // limit) + 1,
            total_pages=total_pages,
            per_page=limit,
        )

    async def get_by_id(self, recept_id: int):
        statement = (
            select(Recept)
            .where(Recept.id == recept_id)
            .options(
                selectinload(Recept.ingredients).selectinload(
                    IngredientRecept.ingredient
                ),
                selectinload(Recept.likes),
                selectinload(Recept.author),
            )
        )
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def create(
        self, recept: Recept, ingredients_data: List[IngredientAmount] = None
    ):
        self.session.add(recept)
        await self.session.flush()
        if ingredients_data:
            for item in ingredients_data:
                link = IngredientRecept(
                    recept_id=recept.id, ingredient_id=item.id, amount=item.amount
                )
                self.session.add(link)
        await self.session.commit()
        query = (
            select(Recept)
            .where(Recept.id == recept.id)
            .options(
                selectinload(Recept.ingredients).selectinload(
                    IngredientRecept.ingredient
                ),
                selectinload(Recept.likes),
                selectinload(Recept.author),
            )
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def delete(self, recept: Recept):
        await self.session.delete(recept)
        await self.session.commit()

    async def set_like(self, recept_id: int, user_id: int):
        if await self.get_by_id(recept_id) is None:
            raise HTTPException(status_code=404, detail="Recept not found")

        like = LikeRecept(recept_id=recept_id, user_id=user_id)
        try:
            self.session.add(like)
            await self.session.commit()
        except IntegrityError:
            raise HTTPException(
                status_code=400, detail="You are already liked this recept."
            )
        return like

    async def delete_like(self, recept_id: int, user_id: int):
        if await self.get_by_id(recept_id) is None:
            raise HTTPException(status_code=404, detail="Recept not found")
        statement = select(LikeRecept).where(
            LikeRecept.recept_id == recept_id, LikeRecept.user_id == user_id
        )
        like_result = await self.session.execute(statement)
        like = like_result.scalar_one_or_none()
        if not like is None:
            await self.session.delete(like)
            await self.session.commit()
        else:
            raise HTTPException(
                status_code=404, detail="Recept and like combination not found"
            )

    async def set_comment(
        self, recept_id: int, user_id: int, text: str, answer_to: int | None = None
    ):
        if await self.get_by_id(recept_id) is None:
            raise HTTPException(status_code=404, detail="Recept not found")

        comment = CommentRecept(
            recept_id=recept_id, user_id=user_id, text=text, answer_to_id=answer_to
        )
        self.session.add(comment)
        await self.session.commit()
        return comment

    async def get_comments(self, recept_id: int, limit: int = 10, offset: int = 0):
        query = (
            select(CommentRecept)
            .where(CommentRecept.recept_id == recept_id)
            .where(CommentRecept.answer_to_id == None)
            .options(
                selectinload(CommentRecept.user),
                selectinload(CommentRecept.replies).options(
                    selectinload(CommentRecept.user),
                    selectinload(CommentRecept.replies).options(
                        selectinload(CommentRecept.user),
                        selectinload(CommentRecept.replies),
                    ),
                ),
            )
            .order_by(CommentRecept.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.session.execute(query)
        comments = result.scalars().all()

        count_statement = (
            select(func.count())
            .select_from(CommentRecept)
            .where(CommentRecept.recept_id == recept_id)
            .where(CommentRecept.answer_to_id == None)
        )
        total_result = await self.session.execute(count_statement)
        total_count = total_result.scalar() or 0
        import math

        total_pages = math.ceil(total_count / limit) if limit > 0 else 1

        return CommentsPaginated(
            items=comments,
            current_page=(offset // limit) + 1,
            total_pages=total_pages,
            per_page=limit,
        )

    async def delete_comment(self, user_id: int, comment_id: int):
        statement = select(CommentRecept).where(CommentRecept.id == comment_id)
        comment_result = await self.session.execute(statement)
        comment = comment_result.scalar_one_or_none()
        if not comment is None:
            if comment.user_id == user_id:
                await self.session.delete(comment)
                await self.session.commit()
            else:
                raise HTTPException(
                    status_code=403, detail="You can't delete this comment."
                )
        else:
            raise HTTPException(status_code=404, detail="Comment not found")

    async def get_user_liked_recepts(
        self, user_id: int, limit: int = 10, offset: int = 0
    ) -> ReceptPaginated:
        # 1. Основний запит з JOIN
        statement = (
            select(Recept)
            .join(LikeRecept)
            .options(
                selectinload(Recept.ingredients).selectinload(
                    IngredientRecept.ingredient
                ),
                selectinload(Recept.likes),
                selectinload(Recept.comments),
            )
            .where(LikeRecept.user_id == user_id)
            .order_by(Recept.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        count_statement = (
            select(func.count(Recept.id))
            .join(LikeRecept)
            .where(LikeRecept.user_id == user_id)
        )
        result = await self.session.execute(statement)
        total_result = await self.session.execute(count_statement)
        recepts = result.scalars().all()
        total_count = total_result.scalar() or 0
        total_pages = math.ceil(total_count / limit) if limit > 0 else 1
        return ReceptPaginated(
            items=recepts,
            current_page=(offset // limit) + 1,
            per_page=limit,
            total_pages=math.ceil(total_count / limit) if limit > 0 else 0,
        )


class IngredientsRepository:
    def __init__(self, session):
        self.session = session

    async def get_by_id(self, ingredient_id: int) -> Optional[Ingredient]:
        return await self.session.get(Ingredient, ingredient_id)

    async def get_all(self) -> List[Ingredient]:
        ingredients = await self.session.execute(select(Ingredient))
        return ingredients.scalars().all()

    async def create(self, ingredient: Ingredient):
        self.session.add(ingredient)
        await self.session.commit()
        await self.session.refresh(ingredient)
        return ingredient

    async def delete(self, ingredient: Ingredient) -> None:
        await self.session.delete(ingredient)
        await self.session.commit()
