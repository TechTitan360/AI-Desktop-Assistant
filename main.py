import tkinter as tk
from tkinter import scrolledtext
from ai.ai_client import LLM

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