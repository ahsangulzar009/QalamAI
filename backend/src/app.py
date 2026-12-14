from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def home():
    return {"message": "Hello World"}

@router.post("/chat")
def chat(message: str):
    return {"reply": message}