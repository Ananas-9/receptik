from fastapi import Depends, Request

from src.db import get_session
from src.recepts.es_repository import UniversalElasticRepository
from src.recepts.repository import ReceptsRepository, IngredientsRepository
from src.recepts.services import ReceptsService,IngredientsService
from src.users.dependencies import get_user_repo

def get_recept_repo(session=Depends(get_session)):
    return ReceptsRepository(session)

def get_elastic_search_client(request: Request):
    return request.app.state.es_client

def get_recepts_service(repo=Depends(get_recept_repo), user_repo=Depends(get_user_repo), es_client=Depends(get_elastic_search_client)):
    return ReceptsService(repo, user_repo, UniversalElasticRepository(es_client=es_client, index="recepts"))

def get_ingredients_repo(session=Depends(get_session)):
    return IngredientsRepository(session)

def get_ingredients_service(repo=Depends(get_ingredients_repo), es_client=Depends(get_elastic_search_client)):
    return IngredientsService(repo, UniversalElasticRepository(es_client=es_client, index="ingredients"))
