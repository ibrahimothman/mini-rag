from fastapi import FastAPI
from dotenv import load_dotenv
load_dotenv()

from routes import base_router, data_router

import langchain_core
print(langchain_core.__version__)


app = FastAPI()
app.include_router(base_router)
app.include_router(data_router)