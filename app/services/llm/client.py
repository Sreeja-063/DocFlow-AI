from openai import OpenAI
from app.core.config import settings

class LLMClient:
    def __init__(self):
        # Example: Using Groq (change URL/key based on your choice)
        self.client = OpenAI(
            base_url="https://api.groq.com/openai/v1",  # Groq URL
            api_key="YOUR_GROQ_API_KEY_HERE"
        )
        self.model = "llama3-70b-8192"  # Groq model

    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            response_format={"type": "json_object"}  # <-- Critical for structured output
        )
        return response.choices[0].message.content