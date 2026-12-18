
from app.engines.text_to_speech import TextToSpeechEngine


engine = TextToSpeechEngine()

samples = [
    {
        "language": "sw",
        "text": "Bidhaa hii ni shilingi elfu moja."
    },
    {
        "language": "fr",
        "text": "Ce produit coûte mille shillings."
    },
    {
        "language": "en",
        "text": "This product costs one thousand shillings."
    }
]


for sample in samples:

    audio = engine.synthesize(
        text=sample["text"],
        language=sample["language"]
    )

    filename = (
        f"tests/output/{sample['language']}.wav"
    )

    with open(filename, "wb") as file:
        file.write(audio)

    print(f"Audio generated: {filename}")
