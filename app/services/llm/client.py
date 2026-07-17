import json
from openai import OpenAI
from app.core.config import settings

class GroqClient:
    def __init__(self):
        self.client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=settings.GROQ_API_KEY
        )
        # Recommended models (you picked Llama 3.3 70B - excellent choice)
        self.model = "llama-3.3-70b-versatile"  # Great for structured JSON
    
    def generate_json(self, prompt: str, temperature: float = 0.7) -> dict:
        """
        Send a prompt to Groq and force it to return valid JSON.
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a QA engineer. Always respond with valid JSON only. Do not add any extra text."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                response_format={"type": "json_object"}  # Forces JSON
            )
            
            raw_output = response.choices[0].message.content
            return json.loads(raw_output)  # Parse to dict
            
        except json.JSONDecodeError as e:
            print(f"⚠️ LLM returned invalid JSON: {e}")
            # Fallback: wrap it in a JSON structure manually
            return {"error": "Invalid JSON from LLM", "raw": raw_output}
        except Exception as e:
            print(f"❌ LLM API error: {e}")
            return {"error": str(e)}

# Singleton instance
groq_client = GroqClient()