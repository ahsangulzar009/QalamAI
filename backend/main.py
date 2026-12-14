import uvicorn
from fastapi import FastAPI

from src.app import router
from src.config.config import get_settings

settings = get_settings()

app = FastAPI(title=settings.app_name)
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run("main:app", port=settings.port, reload=settings.debug)