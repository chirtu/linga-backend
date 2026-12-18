
from app.engines.translation import TranslationEngine

engine = TranslationEngine()

result = engine.translate(
    text="Combien coûte ce produit ?",
    source_language="fr",
    target_language="sw"
)

print("French to Swahili:", result)


result = engine.translate(
    text="Ni shilingi elfu moja.",
    source_language="sw",
    target_language="fr"
)

print("Swahili to French:", result)
