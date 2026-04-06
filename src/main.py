from fastapi import FastAPI
from routes import base_router, asset_router, project_router
from motor.motor_asyncio import AsyncIOMotorClient
from utils.config import get_settings
from beanie import init_beanie
from contextlib import asynccontextmanager
from models import Project, Chunk
from models.assets import Asset, FileAsset, ImageAsset
from store.llm.llm_factory import LLMFactory

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    # startup — connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    await init_beanie(
        database=client[settings.MONGODB_NAME],
        document_models=[
            Project,
            Chunk,
            Asset,
            FileAsset,
            ImageAsset,
        ]
    )

    # initialize llm provider with default settings
    llm_factory = LLMFactory(settings)
    app.llm_generation_client = llm_factory.create(provider=settings.GENERATION_PROVIDER)
    app.llm_generation_client.set_generation_model_id(model_id=settings.GENERATION_MODEL_ID)

    app.llm_embedding_client = llm_factory.create(provider=settings.EMBEDDING_PROVIDER)
    app.llm_embedding_client.set_embedding_model_id(
        model_id=settings.EMBEDDING_MODEL_ID, 
        dimensions=settings.EMBEDDING_DIMENSIONS
    )

    yield

    # shutdown — close connection
    client.close()

   

app = FastAPI(lifespan=lifespan)

app.include_router(base_router)
app.include_router(asset_router)
app.include_router(project_router)