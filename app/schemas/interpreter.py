
from pydantic import BaseModel


class ProcessingTime(BaseModel):

    speech_to_text: float
    translation: float
    text_to_speech: float
    total: float


class InterpreterResponse(BaseModel):

    success: bool
    source_language: str
    target_language: str

    original_text: str
    translated_text: str

    audio_base64: str
    audio_format: str

    processing_time: ProcessingTime
