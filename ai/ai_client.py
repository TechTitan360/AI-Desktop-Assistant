from openai import OpenAI
import threading

_lock = threading.Lock()

class LLM:
    def __init__(self, api_key: str, model: str = "nvidia/llama-3.1-nemotron-ultra-253b-v1"):
        """
        Initialize NVIDIA-hosted LLM via OpenAI-compatible API
        """
        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key
        )
        self.model = model

    def chat(self, prompt: str, timeout: int = 30) -> str:
        """
        Send a prompt to NVIDIA LLM and return response.
        """
        try:
            with _lock:
                completion = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are a helpful anime assistant. Respond in natural English with a friendly, cute anime girl personality. Use spoken language that sounds natural when read aloud. Instead of writing *giggles* or *blushes*, just speak naturally with expressions like 'hehe', 'ehh?', 'wow!', 'kyaa!'. Avoid using asterisk actions. Keep responses conversational, enthusiastic, and speech-friendly."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.6,
                    top_p=0.95,
                    max_tokens=1024,
                    stream=False  # no streaming for now
                )
            return completion.choices[0].message.content.strip()
        except Exception as e:
            return f"[LLM error] {e}"
