
from fastapi import FastAPI
from app.api.v1.translator import router

app = FastAPI(
    title="Linga AI Engine",
    description="Multilingual AI Voice Interpreter",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Linga AI Engine",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "linga-ai-engine"
    }
