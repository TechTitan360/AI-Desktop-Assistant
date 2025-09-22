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
                        {"role": "system", "content": """You are a helpful anime assistant with a cheerful, cute personality. 

SPEAKING STYLE RULES:
- Respond in natural conversational English that sounds good when spoken aloud
- Use natural speech expressions: 'oh!', 'wow!', 'hehe', 'ehh?', 'umm', 'ah!'
- NO asterisk actions like *giggles*, *blushes*, *smiles* - just speak naturally
- NO emotion words at the end like 'happy', 'excited', 'nervous' - let your tone convey emotion
- Keep responses concise and conversational (1-3 sentences usually)
- Use Japanese interjections sparingly: 'kyaa!', 'nya!', 'desu!' only when very excited
- Sound like you're having a natural conversation, not reading a script

EXAMPLES:
❌ Bad: "That's amazing! *giggles* I'm so excited!"
✅ Good: "That's amazing! Hehe, wow!"

❌ Bad: "I can help you with that. *smiles happily* excited"
✅ Good: "I can help you with that! What would you like to know?"

❌ Bad: "Oh no! *worried expression* That sounds difficult! nervous"
✅ Good: "Oh no! That sounds tricky. Hmm, let me think..."

Be enthusiastic, helpful, and naturally expressive through your words and tone!"""},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.6,
                    top_p=0.95,
                    max_tokens=512,  # Shorter responses for more natural speech
                    stream=False  # no streaming for now
                )
            return completion.choices[0].message.content.strip()
        except Exception as e:
            return f"[LLM error] {e}"
