from fastapi import FastAPI
from routes import base_router, file_router, project_router
from motor.motor_asyncio import AsyncIOMotorClient
from utils.config import get_settings
from beanie import init_beanie
from contextlib import asynccontextmanager
from models import Project, Chunk, File

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    # startup — connect to MongoDB
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    await init_beanie(
        database=client[settings.MONGODB_NAME],
        document_models=[Project, Chunk, File]     # register all beanie models here
    )
    
    yield

    # shutdown — close connection
    client.close()
   

app = FastAPI(lifespan=lifespan)

app.include_router(base_router)
app.include_router(file_router)
app.include_router(project_router)