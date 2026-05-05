from typing import Optional, List

from fastapi import APIRouter, UploadFile, File
from fastapi import Depends

from src.recepts.dependencies import get_recepts_service, get_ingredients_service
from src.recepts.schema import ReceptCreate, IngredientCreate, ReceptDetail, ReceptList, ReceptPaginated, CommentCreate, \
    LikeCreated, CommentCreated, IngredientList
from src.users.dependencies import get_current_user, get_optional_current_user
from src.users.models import User

router = APIRouter()

@router.get("/recepts", response_model=ReceptPaginated)
async def get_all_recepts(page: int|None = 1, recept_services=Depends(get_recepts_service)):
    return await recept_services.get_all(page)

@router.get("/recepts/search", response_model=ReceptPaginated)
async def get_search_recepts(page:int|None=1, search_name=None, min_kcal=None, max_kcal=None, min_protein=None, max_protein=None, min_fat=None, max_fat=None, min_carbs=None, max_carbs=None, recept_services=Depends(get_recepts_service)):
    return await recept_services.search(page, search_name, min_kcal, max_kcal, min_protein, max_protein, min_fat, max_fat, min_carbs, max_carbs)

@router.get("/user/my", response_model=ReceptPaginated)
async def get_my_recepts(page:int|None=1, recept_services=Depends(get_recepts_service), current_user: User = Depends(get_current_user)):
    return await recept_services.get_user_recepts(current_user, page)

@router.get("/recepts/user/{username}", response_model=ReceptPaginated)
async def get_user_recept(username: str, page:int|None=1, recept_services=Depends(get_recepts_service)):
    return await recept_services.get_username_recepts(username, page)

@router.get("/recept/{recept_id}", response_model=ReceptDetail)
async def get_recept(recept_id: int, recept_services=Depends(get_recepts_service), current_user: User = Depends(get_optional_current_user)):
    return await recept_services.get_with_id(recept_id, current_user)

@router.get("/recept/{recept_id}/comments/")
async def get_comments_recept(recept_id: int, page:int=1, recept_services=Depends(get_recepts_service)):
    return await recept_services.get_comments(recept_id, page)

@router.post("/recept/{recept_id}/like", response_model=LikeCreated)
async def set_like_recept(recept_id: int, recept_services=Depends(get_recepts_service), current_user: User = Depends(get_current_user)):
    return await recept_services.set_like(recept_id, current_user)

@router.delete("/recept/{recept_id}/like")
async def delete_like_recept(recept_id: int, recept_services=Depends(get_recepts_service), current_user: User = Depends(get_current_user)):
    return await recept_services.delete_like(recept_id, current_user)

@router.post("/recept/{recept_id}/comments", response_model=CommentCreated)
async def set_comment_recept(recept_id: int, form: CommentCreate, recept_services=Depends(get_recepts_service), current_user: User = Depends(get_current_user)):
    return await recept_services.set_comment(recept_id, current_user, form.text, form.answer_id)

@router.delete("/recept/{recept_id}/comments/{comment_id}")
async def delete_like_recept(recept_id: int, comment_id: int, recept_services=Depends(get_recepts_service), current_user: User = Depends(get_current_user)):
    return await recept_services.delete_comment(comment_id, current_user)

@router.post("/recept", response_model=ReceptDetail)
async def create_recept(form_data: ReceptCreate = Depends(ReceptCreate.as_form), image: Optional[UploadFile] = File(None), recept_services=Depends(get_recepts_service), current_user: User = Depends(get_current_user)):
    return await recept_services.create(form_data, image, current_user)

@router.delete("/recept/{id}")
async def delete_recept(id: int, recept_services=Depends(get_recepts_service), current_user: User = Depends(get_current_user)):
    return await recept_services.delete_recept(id, current_user)

# TODO: pagination and response_model
@router.get("/ingredient", response_model=List[IngredientList])
async def get_all_ingredients(name: str="",ingredient_services=Depends(get_ingredients_service)):
    return await ingredient_services.get_with_name(name)

# TODO: response_model
@router.post("/ingredient", response_model=IngredientList)
async def create_ingredient(ingredient: IngredientCreate, ingredient_services=Depends(get_ingredients_service), current_user: User = Depends(get_current_user)):
    return await ingredient_services.create(ingredient, current_user)

@router.delete("/ingredient/{id}")
async def delete_ingredient(id: int, ingredient_services=Depends(get_ingredients_service), current_user: User = Depends(get_current_user)):
    return await ingredient_services.delete_ingredient(id, current_user)

@router.get("/user/likes", response_model=ReceptPaginated)
async def get_user_likes(page:int=1, recept_services=Depends(get_recepts_service), current_user: User = Depends(get_current_user)):
    return await recept_services.get_my_likes(current_user, page)