
import whisper
import torch

from threading import Lock
from app.core.languages import SUPPORTED_LANGUAGES


class SpeechToTextEngine:

    def __init__(self, model_name: str = "base"):

        self.model_name = model_name

        self.device = (
            "cuda" if torch.cuda.is_available()
            else "cpu"
        )

        self.lock = Lock()

        print("Loading speech recognition model...")

        self.model = whisper.load_model(
            self.model_name,
            device=self.device
        )

        print("Speech-to-Text engine is ready.")


    def transcribe(
        self,
        audio_path: str,
        language: str = None
    ) -> dict:

        if language and language not in SUPPORTED_LANGUAGES:
            raise ValueError("Unsupported language")

        with self.lock, torch.inference_mode():

            result = self.model.transcribe(
                audio_path,
                language=language,
                task="transcribe",
                fp16=self.device == "cuda",
                verbose=False
            )

        return {
            "text": result["text"].strip(),
            "language": result["language"]
        }
