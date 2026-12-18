
import io
import torch
import numpy as np

from scipy.io.wavfile import write
from threading import Lock
from transformers import VitsModel, AutoTokenizer

from app.core.voices import SUPPORTED_VOICES


class TextToSpeechEngine:

    def __init__(self):

        self.device = (
            "cuda" if torch.cuda.is_available()
            else "cpu"
        )

        self.models = {}
        self.tokenizers = {}
        self.lock = Lock()


    def load_model(self, language: str):

        if language not in SUPPORTED_VOICES:
            raise ValueError("Unsupported voice language")

        if language in self.models:
            return

        model_name = SUPPORTED_VOICES[language]["model"]

        print(f"Loading TTS model: {model_name}")

        tokenizer = AutoTokenizer.from_pretrained(
            model_name
        )

        model = VitsModel.from_pretrained(
            model_name
        ).to(self.device)

        model.eval()

        self.tokenizers[language] = tokenizer
        self.models[language] = model

        print(f"TTS model for {language} is ready.")


    def synthesize(
        self,
        text: str,
        language: str
    ) -> bytes:

        if not text.strip():
            raise ValueError("Text cannot be empty")

        with self.lock, torch.inference_mode():

            self.load_model(language)

            tokenizer = self.tokenizers[language]
            model = self.models[language]

            inputs = tokenizer(
                text,
                return_tensors="pt"
            ).to(self.device)

            output = model(**inputs).waveform

            waveform = (
                output.squeeze()
                .cpu()
                .numpy()
            )

            waveform = np.clip(
                waveform, -1.0, 1.0
            )

            audio = (
                waveform * 32767
            ).astype(np.int16)

            buffer = io.BytesIO()

            write(
                buffer,
                model.config.sampling_rate,
                audio
            )

            return buffer.getvalue()
