import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

genai.configure(api_key=api_key)

model = genai.GenerativeModel("models/gemini-2.0-flash")

response = model.generate_content("Generate a c++ solution for solving dfs for a balanced tree.")

print("Gemini API is working!\n")
print(response.text)
