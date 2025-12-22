import logging

import uvicorn
from fastapi import FastAPI
from app.api import router

app = FastAPI()
app.include_router(router, prefix="/api/v1")
logger = logging.getLogger(__name__)


if __name__ == "__main__":
    uvicorn.run("app.main:app", reload=True)