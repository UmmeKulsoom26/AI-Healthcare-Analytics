import google.generativeai as genai

# 🔑 Replace this with your Gemini API key from Google AI Studio
genai.configure(api_key="AIzaSyBQj1i8ub_4NI0cn4tUN2abFSG0Sh4GtpU")

models = genai.list_models()
for m in models:
    print(m.name)