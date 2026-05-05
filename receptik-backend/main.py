from contextlib import asynccontextmanager

from elasticsearch import AsyncElasticsearch
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.config import settings
from src.recepts.routes import router as recepts_router
from src.users.routes import router as users_router
from starlette.staticfiles import StaticFiles


@asynccontextmanager
async def lifespan(app: FastAPI):
    es_client = AsyncElasticsearch(
        f"http://{settings.ES_HOST}:9200",
        basic_auth=(settings.ES_USER, settings.ES_PASSWORD),
        verify_certs=settings.ES_VERIFY_CERTS,
        ssl_show_warn=settings.ES_VERIFY_CERTS,
    )
    app.state.es_client = es_client
    yield
    await app.state.es_client.close()


app = FastAPI(lifespan=lifespan)

origins = ["http://localhost:5173", "http://localhost"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(recepts_router)
app.include_router(users_router)

app.mount("/media", StaticFiles(directory=settings.MEDIA_FOLDER), name="media")
