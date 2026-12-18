
import os
import tempfile

from pathlib import Path
from functools import lru_cache
from typing import Optional

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    HTTPException
)

from app.engines.speech_to_text import SpeechToTextEngine
from app.schemas.speech import TranscriptionResponse
from app.core.languages import SUPPORTED_LANGUAGES


router = APIRouter(
    prefix="/api/v1",
    tags=["Speech"]
)


@lru_cache(maxsize=1)
def get_speech_engine():
    return SpeechToTextEngine()


ALLOWED_EXTENSIONS = {
    ".wav",
    ".mp3",
    ".m4a",
     ".mp4",
    ".ogg",
    ".flac",
    ".webm"
}

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post(
    "/transcribe",
    response_model=TranscriptionResponse
)
def transcribe_audio(
    audio: UploadFile = File(...),
    language: Optional[str] = Form(None)
):

    extension = Path(
        audio.filename or ""
    ).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Unsupported audio format"
        )

    if language and language not in SUPPORTED_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported language"
        )

    temp_path = None

    try:

        content = audio.file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Audio file is too large"
            )

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Audio file is empty"
            )

        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp_file:

            temp_file.write(content)
            temp_path = temp_file.name

        result = get_speech_engine().transcribe(
            audio_path=temp_path,
            language=language
        )

        return TranscriptionResponse(
            success=True,
            text=result["text"],
            language=result["language"]
        )

    except HTTPException:
        raise

    except RuntimeError:
        raise HTTPException(
            status_code=422,
            detail="Unable to process audio"
        )

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        audio.file.close()
