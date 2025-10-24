import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

print("Listing available Gemini models...\n")

models = genai.list_models()
for m in models:
    print(m.name)
    if hasattr(m, "supported_generation_methods"):
        print("  supports:", m.supported_generation_methods)
