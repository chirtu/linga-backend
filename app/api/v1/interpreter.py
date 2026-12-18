
import os
import tempfile

from pathlib import Path
from typing import Optional

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    HTTPException
)

from app.services.interpreter_service import InterpreterService
from app.schemas.interpreter import InterpreterResponse

from app.api.v1.speech import get_speech_engine
from app.api.v1.translator import engine as translation_engine
from app.api.v1.tts import engine as tts_engine

from app.core.languages import SUPPORTED_LANGUAGES
from app.core.voices import SUPPORTED_VOICES


router = APIRouter(
    prefix="/api/v1",
    tags=["Interpreter"]
)


ALLOWED_EXTENSIONS = {
    ".wav",
    ".mp3",
    ".m4a",
    ".mp4"
    ".ogg",
    ".flac",
    ".webm"
}

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post(
    "/interpret",
    response_model=InterpreterResponse
)
def interpret_audio(
    audio: UploadFile = File(...),
    target_language: str = Form(...),
    source_language: Optional[str] = Form(None)
):

    temp_path = None

    try:

        extension = Path(
            audio.filename or ""
        ).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=415,
                detail="Unsupported audio format"
            )

        if (
            target_language not in SUPPORTED_LANGUAGES
            or target_language not in SUPPORTED_VOICES
        ):
            raise HTTPException(
                status_code=400,
                detail="Unsupported target language"
            )

        if (
            source_language
            and source_language not in SUPPORTED_LANGUAGES
        ):
            raise HTTPException(
                status_code=400,
                detail="Unsupported source language"
            )

        content = audio.file.read(MAX_FILE_SIZE + 1)

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Empty audio file"
            )

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Audio file is too large"
            )

        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp_file:

            temp_path = temp_file.name
            temp_file.write(content)

        interpreter = InterpreterService(
            speech_engine=get_speech_engine(),
            translation_engine=translation_engine,
            tts_engine=tts_engine
        )

        result = interpreter.interpret(
            audio_path=temp_path,
            source_language=source_language,
            target_language=target_language
        )

        return result

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError:
        raise HTTPException(
            status_code=500,
            detail="Unable to process audio"
        )

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        audio.file.close()
