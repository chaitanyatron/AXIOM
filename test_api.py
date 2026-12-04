
import os
from dotenv import load_dotenv
from google import genai

load_dotenv(".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found.")

client = genai.Client(api_key=api_key)

print("Connecting to Gemini...")
print("\nAvailable generation models:\n")

for model in client.models.list():
    if "generateContent" in (model.supported_actions or []):
        print(model.name)

print("\nAPI connection successful!")
