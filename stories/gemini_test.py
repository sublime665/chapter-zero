
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.conf import settings
from google import genai


if not settings.GEMINI_API_KEY:
    raise ValueError(
        "Gemini API key not found. Check your .env file."
    )

print("Connecting to Google Gemini...")

client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)

response = client.interactions.create(
    model=settings.GEMINI_MODEL,
    input="Reply with exactly: Chapter Zero is connected!"
)

print("\nGemini response:")
print(response.output_text)
