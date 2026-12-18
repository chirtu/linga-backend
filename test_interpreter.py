
import base64

from pathlib import Path

from app.engines.translation import TranslationEngine
from app.engines.speech_to_text import SpeechToTextEngine
from app.engines.text_to_speech import TextToSpeechEngine

from app.services.interpreter_service import InterpreterService


interpreter = InterpreterService(
    speech_engine=SpeechToTextEngine(),
    translation_engine=TranslationEngine(),
    tts_engine=TextToSpeechEngine()
)


result = interpreter.interpret(
    audio_path="tests/audio/red.mp4",
    source_language="sw",
    target_language="fr"
)


print("Source:", result["source_language"])
print("Target:", result["target_language"])

print("Original:", result["original_text"])
print("Translated:", result["translated_text"])

print("Processing time:", result["processing_time"])


audio = base64.b64decode(
    result["audio_base64"]
)

output = Path("tests/output/french_translation.wav")

output.parent.mkdir(
    parents=True,
    exist_ok=True
)

output.write_bytes(audio)

print(f"Audio saved: {output}")
