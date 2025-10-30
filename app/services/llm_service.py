from typing import Dict, Optional

import google.generativeai as genai
from app.config import settings  # assuming you store API keys here
from app.utils.logger import app_logger


class LLMService:
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.genai_client = genai  # the genai module acts as the client

    def generate_response(
            self,
            query: str,
            context: Optional[str] = None,
            custom_prompt: Optional[str] = None,
            model: str = "gemini-2.5-flash"
    ) -> Dict[str, str]:
        try:
            system_prompt = custom_prompt or "You are a helpful assistant. Answer questions accurately and concisely."

            user_message = query
            if context:
                user_message = f"Context:\n{context}\n\nQuestion: {query}"

            # Gemini uses `generate_content`, not `.chat.completions.create`
            response = self.genai_client.GenerativeModel(model).generate_content(
                f"{system_prompt}\n\n{user_message}"
            )

            answer = response.text

            return {
                "response": answer,
                "model": model,
                "tokens_used": None  # Gemini doesn't return token usage like OpenAI
            }

        except Exception as e:
            app_logger.error(f"Error generating LLM response: {str(e)}")
            raise
