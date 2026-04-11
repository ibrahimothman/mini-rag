from dependencies.llm import get_generation_client

class GenerationService:

    def __init__(self):
        self.client = get_generation_client()

    def generate_text(
        self, prompt: str,
        messages: list[dict],
        temperature: float | None = None, 
        max_output_tokens: int | None = None
    ) -> str:

        return self.client.generate_text(prompt, messages, temperature, max_output_tokens)