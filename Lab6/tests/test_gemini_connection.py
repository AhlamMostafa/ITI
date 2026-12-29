
from google import genai
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

# Check that the API key exists
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found.")

# Create Gemini client
client = genai.Client(api_key=api_key)

# Send a simple test request
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Reply with exactly: Gemini connection successful."
)

print("Gemini response:")
print(response.text)
