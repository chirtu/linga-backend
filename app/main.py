
from fastapi import FastAPI

from app.api.v1.translator import router as translation_router
from app.api.v1.speech import router as speech_router
from app.api.v1.tts import router as tts_router
from app.api.v1.interpreter import router as interpreter_router


app = FastAPI(
    title="Linga AI Engine",
    description="Multilingual AI Voice Interpreter",
    version="1.0.0"
)


app.include_router(translation_router)
app.include_router(speech_router)
app.include_router(tts_router)
app.include_router(interpreter_router)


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
