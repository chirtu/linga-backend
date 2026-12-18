
from app.engines.speech_to_text import SpeechToTextEngine

engine = SpeechToTextEngine()

result = engine.transcribe(
    audio_path="tests/audio/red.mp4",
    language="sw"
)

print("Detected Language:", result["language"])
print("Transcription:", result["text"])
