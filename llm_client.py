import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class LLMClient:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY not found in .env")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-3-flash-preview')

    def generate_response(self, prompt: str, context: str = "", response_schema=None) -> str:
        """
        Generates a response from the LLM based on the prompt and context.
        If response_schema is provided, it attempts to return a structured object.
        """
        full_prompt = f"{context}\n\n{prompt}" if context else prompt
        
        try:
            if response_schema:
                # Use strict JSON generation if a schema is provided
                response = self.model.generate_content(
                    full_prompt,
                    generation_config=genai.GenerationConfig(
                        response_mime_type="application/json",
                        response_schema=response_schema
                    )
                )
                return response.text
            else:
                response = self.model.generate_content(full_prompt)
                return response.text
        except Exception as e:
            return f"Error generating response: {e}"
