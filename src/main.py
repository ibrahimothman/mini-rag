from fastapi import FastAPI
from routes import base_router, asset_router, project_router, vector_db_router, chunk_router, conversation_router
from motor.motor_asyncio import AsyncIOMotorClient
from utils.config import get_settings
from beanie import init_beanie
from contextlib import asynccontextmanager
from models import Project, Chunk, Conversation, Message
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
            Conversation,
            Message,
        ]
    )

    yield

    # shutdown — close connection
    client.close()

   

app = FastAPI(lifespan=lifespan)

app.include_router(base_router)
app.include_router(asset_router)
app.include_router(project_router)
app.include_router(conversation_router)
app.include_router(vector_db_router)
app.include_router(chunk_router)