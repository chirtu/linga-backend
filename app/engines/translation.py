
import torch
from threading import Lock
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

from app.core.languages import SUPPORTED_LANGUAGES


class TranslationEngine:

    def __init__(self):
        self.model_name = "facebook/nllb-200-distilled-600M"

        self.device = (
            "cuda" if torch.cuda.is_available()
            else "cpu"
        )

        print("Loading translation model...")

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name
        )

        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            self.model_name
        ).to(self.device)

        self.model.eval()
        self.lock = Lock()

        print("Translation engine is ready.")


    def translate(
        self,
        text: str,
        source_language: str,
        target_language: str
    ) -> str:

        if source_language not in SUPPORTED_LANGUAGES:
            raise ValueError("Unsupported source language")

        if target_language not in SUPPORTED_LANGUAGES:
            raise ValueError("Unsupported target language")

        if source_language == target_language:
            return text

        source_code = SUPPORTED_LANGUAGES[
            source_language
        ]["code"]

        target_code = SUPPORTED_LANGUAGES[
            target_language
        ]["code"]

        with self.lock, torch.inference_mode():

            self.tokenizer.src_lang = source_code

            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                max_length=512
            ).to(self.device)

            translated_tokens = self.model.generate(
                **inputs,
                forced_bos_token_id=(
                    self.tokenizer.convert_tokens_to_ids(
                        target_code
                    )
                ),
                max_new_tokens=256,
                num_beams=4
            )

            translated_text = self.tokenizer.batch_decode(
                translated_tokens,
                skip_special_tokens=True
            )[0]

        return translated_text
