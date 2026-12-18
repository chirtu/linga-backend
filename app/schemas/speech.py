
from pydantic import BaseModel


class TranscriptionResponse(BaseModel):

    success: bool
    text: str
    language: str
