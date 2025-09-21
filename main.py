import tkinter as tk
from tkinter import scrolledtext
from ai.ai_client import LLM
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize AI client
def initialize_ai():
    """Initialize the AI client with API key and model from environment"""
    api_key = os.getenv("NVIDIA_API_KEY")
    model_name = os.getenv("MODEL_NAME", "nvidia/llama-3.1-nemotron-ultra-253b-v1")
    
    if not api_key:
        return None
    try:
        return LLM(api_key=api_key, model=model_name)
    except Exception as e:
        print(f"Failed to initialize AI client: {e}")
        return None

# Global AI client
ai_client = initialize_ai()

def chat_with_ai(user_input):
    """Send user input to AI and get response"""
    if not ai_client:
        return "⚠️ AI client not initialized. Please set your NVIDIA_API_KEY environment variable."
    
    try:
        response = ai_client.chat(user_input)
        return response
    except Exception as e:
        return f"❌ Error getting AI response: {e}"

def send_message():
    user_input = entry.get()
    if not user_input.strip():
        return
    chat_box.insert(tk.END, f"👤 You: {user_input}\n")
    entry.delete(0, tk.END)

    ai_response = chat_with_ai(user_input)
    chat_box.insert(tk.END, f"🤖 AI: {ai_response}\n\n")
    chat_box.see(tk.END)

# Window
root = tk.Tk()
root.title("Anime AI Desktop Assistant")
root.geometry("600x500")

# Chat Display
chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, state='normal')
chat_box.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

# Input
entry = tk.Entry(root, width=70)
entry.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.X, expand=True)

# Send Button
send_btn = tk.Button(root, text="Send", command=send_message)
send_btn.pack(side=tk.RIGHT, padx=10, pady=10)

# Enter key bhi work kare
root.bind("<Return>", lambda event: send_message())

root.mainloop()