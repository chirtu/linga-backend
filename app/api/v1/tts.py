
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from app.engines.text_to_speech import TextToSpeechEngine
from app.schemas.tts import SynthesisRequest
from app.core.voices import SUPPORTED_VOICES


router = APIRouter(
    prefix="/api/v1",
    tags=["Text-to-Speech"]
)

engine = TextToSpeechEngine()


@router.get("/voices")
def get_voices():
    return SUPPORTED_VOICES


@router.post(
    "/synthesize",
    response_class=Response,
    responses={
        200: {
            "content": {
                "audio/wav": {
                    "schema": {
                        "type": "string",
                        "format": "binary"
                    }
                }
            }
        }
    }
)
def synthesize(request: SynthesisRequest):

    try:

        audio = engine.synthesize(
            text=request.text,
            language=request.language
        )

        return Response(
            content=audio,
            media_type="audio/wav",
            headers={
                "Content-Disposition":
                'inline; filename="speech.wav"'
            }
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
