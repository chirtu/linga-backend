
import base64
import time

from typing import Optional

from app.engines.translation import TranslationEngine
from app.engines.speech_to_text import SpeechToTextEngine
from app.engines.text_to_speech import TextToSpeechEngine

from app.core.languages import SUPPORTED_LANGUAGES
from app.core.voices import SUPPORTED_VOICES


class InterpreterService:

    def __init__(
        self,
        speech_engine: SpeechToTextEngine,
        translation_engine: TranslationEngine,
        tts_engine: TextToSpeechEngine
    ):

        self.speech_engine = speech_engine
        self.translation_engine = translation_engine
        self.tts_engine = tts_engine


    def interpret(
        self,
        audio_path: str,
        target_language: str,
        source_language: Optional[str] = None
    ) -> dict:

        start_time = time.perf_counter()

        if target_language not in SUPPORTED_LANGUAGES:
            raise ValueError("Unsupported target language")

        if target_language not in SUPPORTED_VOICES:
            raise ValueError("Target voice is not supported")

        if (
            source_language
            and source_language not in SUPPORTED_LANGUAGES
        ):
            raise ValueError("Unsupported source language")

        # STEP 1: Speech-to-Text

        speech_start = time.perf_counter()

        transcription = self.speech_engine.transcribe(
            audio_path=audio_path,
            language=source_language
        )

        original_text = transcription["text"].strip()
        detected_language = transcription["language"]

        source_language = (
            source_language or detected_language
        )

        if not original_text:
            raise ValueError("No speech detected")

        speech_time = time.perf_counter() - speech_start

        # STEP 2: Translation

        translation_start = time.perf_counter()

        translated_text = self.translation_engine.translate(
            text=original_text,
            source_language=source_language,
            target_language=target_language
        )

        translation_time = (
            time.perf_counter() - translation_start
        )

        # STEP 3: Text-to-Speech

        tts_start = time.perf_counter()

        audio_bytes = self.tts_engine.synthesize(
            text=translated_text,
            language=target_language
        )

        tts_time = time.perf_counter() - tts_start

        # STEP 4: Encode audio

        audio_base64 = base64.b64encode(
            audio_bytes
        ).decode("utf-8")

        total_time = time.perf_counter() - start_time

        return {
            "success": True,
            "source_language": source_language,
            "target_language": target_language,
            "original_text": original_text,
            "translated_text": translated_text,
            "audio_base64": audio_base64,
            "audio_format": "wav",
            "processing_time": {
                "speech_to_text": round(speech_time, 3),
                "translation": round(translation_time, 3),
                "text_to_speech": round(tts_time, 3),
                "total": round(total_time, 3)
            }
        }
