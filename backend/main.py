

import uvicorn

from fastapi import FastAPI
from src.app import router

app = FastAPI()
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run("main:app", port=3001, reload=True)