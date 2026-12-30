import time

from google import genai

from app.core.config import settings


class GeminiClient:

    MODEL_NAME = "gemini-3.5-flash-lite"

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

    def generate(self, prompt: str) -> str:

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        max_attempts = 3

        for attempt in range(max_attempts):
            try:
                response = self.client.models.generate_content(
                    model=self.MODEL_NAME,
                    contents=prompt
                )

                if not response.text:
                    raise RuntimeError(
                        "Gemini returned an empty response"
                    )

                return response.text

            except Exception as error:
                if attempt == max_attempts - 1:
                    raise

                print(
                    f"Gemini request failed. "
                    f"Retrying ({attempt + 1}/{max_attempts})..."
                )

                time.sleep(2 ** attempt)


gemini_client = GeminiClient()
