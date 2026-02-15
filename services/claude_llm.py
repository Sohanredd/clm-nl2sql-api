# Claude LLM integration for chatbot
import os
import anthropic

class ClaudeLLM:
    def __init__(self, api_key=None, model="claude-3-5-sonnet-20241022"):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model
        try:
            self.client = anthropic.Anthropic(api_key=self.api_key)
        except Exception:
            self.client = None

    def ask(self, prompt):
        if not self.client or not self.api_key:
            return "Claude API not available. Set ANTHROPIC_API_KEY to enable."
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text if response.content else "No response."
        except Exception as e:
            return f"LLM error: {e}"
