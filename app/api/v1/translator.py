
from fastapi import APIRouter, HTTPException

from app.engines.translation import TranslationEngine
from app.schemas.translation import (
    TranslationRequest,
    TranslationResponse
)
from app.core.languages import SUPPORTED_LANGUAGES


router = APIRouter(
    prefix="/api/v1",
    tags=["Translation"]
)

engine = TranslationEngine()


@router.get("/languages")
def get_languages():
    return SUPPORTED_LANGUAGES


@router.post(
    "/translate",
    response_model=TranslationResponse
)
def translate(request: TranslationRequest):

    try:
        translated_text = engine.translate(
            text=request.text,
            source_language=request.source_language,
            target_language=request.target_language
        )

        return TranslationResponse(
            success=True,
            original_text=request.text,
            translated_text=translated_text,
            source_language=request.source_language,
            target_language=request.target_language
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
