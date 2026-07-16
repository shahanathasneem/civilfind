from google import genai
from django.conf import settings
import time

client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)

def ask_gemini(question):

    for _ in range(3):

        try:

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=question
            )

            return response.text

        except Exception as e:

            if "503" in str(e):
                time.sleep(2)
                continue

            return f"AI Error: {str(e)}"

    return "AI service is busy right now. Please try again in a few moments."