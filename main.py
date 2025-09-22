import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
from ai.ai_client import LLM
from ai.voice import get_voice_assistant
import os
from dotenv import load_dotenv
import threading
import webbrowser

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

# Global AI client and voice assistant
ai_client = initialize_ai()
voice_assistant = get_voice_assistant()

def chat_with_ai(user_input):
    """Send user input to AI and get response"""
    if not ai_client:
        return "⚠️ AI client not initialized. Please set your NVIDIA_API_KEY environment variable."
    try:
        response = ai_client.chat(user_input)
        return response
    except Exception as e:
        return f"❌ Error getting AI response: {e}"

def update_status(message):
    """Update the status message in the character viewport"""
    instructions_label.config(text=message)

def send_message():
    """Send message and get AI response with voice-only output"""
    user_input = entry.get().strip()
    if not user_input:
        return
    
    # Clear input and disable controls during processing
    entry.delete(0, tk.END)
    entry.config(state='disabled')
    send_btn.config(state='disabled')
    voice_btn.config(state='disabled')
    
    # Update status
    update_status("🤖 AI is thinking...")
    
    def process_ai_response():
        """Process AI response in background thread - Voice only, no text display"""
        try:
            # Get AI response
            ai_response = chat_with_ai(user_input)
            
            # Speak response with emotion and Live2D sync (no text display)
            update_status("🎭 Character is speaking...")
            voice_assistant.respond_with_ai_emotion(user_input, ai_response, block=False)
            
            # Update status after speaking starts
            threading.Timer(1.0, lambda: update_status("🎤 Ready for voice input...")).start()
            
        except Exception as e:
            update_status(f"❌ Error: {e}")
        finally:
            # Re-enable input
            entry.config(state='normal')
            send_btn.config(state='normal')
            voice_btn.config(state='normal')
    
    # Process in background thread
    threading.Thread(target=process_ai_response, daemon=True).start()

def voice_input():
    """Handle voice input with status updates"""
    voice_btn.config(state='disabled', text="🎤 Listening...")
    update_status("🎤 Listening for your voice...")
    
    def process_voice():
        """Process voice input in background thread"""
        try:
            # Listen for voice input
            voice_text = voice_assistant.listen_for_voice_command(timeout=8)
            
            if voice_text:
                # Display voice input in entry field
                entry.delete(0, tk.END)
                entry.insert(0, voice_text)
                update_status(f"🎤 Heard: {voice_text}")
                
                # Automatically send the message
                send_message()
            else:
                update_status("🎤 No voice detected. Try again...")
                
        except Exception as e:
            update_status(f"🎤 Voice error: {e}")
        finally:
            voice_btn.config(state='normal', text="🎤 Voice")
    
    # Process in background thread
    threading.Thread(target=process_voice, daemon=True).start()

def show_voice_settings():
    """Show voice settings dialog"""
    settings_window = tk.Toplevel(root)
    settings_window.title("Voice Settings")
    settings_window.geometry("400x300")
    settings_window.resizable(False, False)
    
    # Voice selection
    tk.Label(settings_window, text="Japanese Voice:", font=("Arial", 10, "bold")).pack(pady=5)
    
    voice_var = tk.StringVar(value=voice_assistant.tts.voice)
    voice_combo = ttk.Combobox(settings_window, textvariable=voice_var, 
                              values=voice_assistant.get_available_voices(), 
                              state="readonly", width=40)
    voice_combo.pack(pady=5)
    
    # Speaking rate
    tk.Label(settings_window, text="Speaking Rate:", font=("Arial", 10, "bold")).pack(pady=(15,5))
    rate_var = tk.StringVar(value=voice_assistant.voice_settings["rate"])
    rate_frame = tk.Frame(settings_window)
    rate_frame.pack(pady=5)
    
    tk.Radiobutton(rate_frame, text="Slow (-20%)", variable=rate_var, value="-20%").pack(side=tk.LEFT)
    tk.Radiobutton(rate_frame, text="Normal", variable=rate_var, value="+0%").pack(side=tk.LEFT)
    tk.Radiobutton(rate_frame, text="Fast (+20%)", variable=rate_var, value="+20%").pack(side=tk.LEFT)
    
    # Pitch
    tk.Label(settings_window, text="Voice Pitch:", font=("Arial", 10, "bold")).pack(pady=(15,5))
    pitch_var = tk.StringVar(value=voice_assistant.voice_settings["pitch"])
    pitch_frame = tk.Frame(settings_window)
    pitch_frame.pack(pady=5)
    
    tk.Radiobutton(pitch_frame, text="Low (-10%)", variable=pitch_var, value="-10%").pack(side=tk.LEFT)
    tk.Radiobutton(pitch_frame, text="Normal", variable=pitch_var, value="+0%").pack(side=tk.LEFT)
    tk.Radiobutton(pitch_frame, text="High (+10%)", variable=pitch_var, value="+10%").pack(side=tk.LEFT)
    
    # Live2D sync
    live2d_var = tk.BooleanVar(value=voice_assistant.voice_settings["live2d_sync"])
    tk.Checkbutton(settings_window, text="Enable Live2D Animation Sync", 
                  variable=live2d_var, font=("Arial", 10)).pack(pady=15)
    
    # Buttons
    button_frame = tk.Frame(settings_window)
    button_frame.pack(pady=20)
    
    def apply_settings():
        voice_assistant.set_voice(voice_var.get())
        voice_assistant.set_voice_settings(
            rate=rate_var.get(),
            pitch=pitch_var.get(),
            live2d_sync=live2d_var.get()
        )
        messagebox.showinfo("Settings", "Voice settings applied!")
        settings_window.destroy()
    
    def test_voice():
        voice_assistant.speak_with_emotion("Hello! This is a test of English with Japanese accent! Kawaii desu ne!", "happy", block=False)
    
    tk.Button(button_frame, text="Test Voice", command=test_voice, bg="#e8f4fd").pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="Apply", command=apply_settings, bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="Cancel", command=settings_window.destroy, bg="#f44336", fg="white").pack(side=tk.LEFT, padx=5)

# Create main window
root = tk.Tk()
root.title("🤖 Anime AI Desktop Assistant")
root.geometry("700x600")
root.configure(bg="#f0f8ff")

# Title frame
title_frame = tk.Frame(root, bg="#4a90e2", height=60)
title_frame.pack(fill=tk.X)
title_frame.pack_propagate(False)

title_label = tk.Label(title_frame, text="🎭 Anime AI Assistant with Live2D", 
                      font=("Arial", 16, "bold"), fg="white", bg="#4a90e2")
title_label.pack(expand=True)

# Chat display frame - Replace with Live2D Character Viewport
character_frame = tk.Frame(root, bg="#000000", relief=tk.SUNKEN, bd=2)
character_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

# Live2D Character Viewport
character_viewport = tk.Frame(character_frame, bg="#000000", height=400)
character_viewport.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

# Character status and instructions
status_frame = tk.Frame(character_viewport, bg="#1a1a1a")
status_frame.pack(fill=tk.X, pady=(0,5))

# VTube Studio instructions
instructions_label = tk.Label(status_frame, 
                            text="🎭 Your Live2D Character appears here when VTube Studio is connected", 
                            font=("Arial", 10), fg="#ffffff", bg="#1a1a1a")
instructions_label.pack(pady=5)

# Character display area
character_display = tk.Frame(character_viewport, bg="#000000", relief=tk.SUNKEN, bd=1)
character_display.pack(fill=tk.BOTH, expand=True)

# Placeholder for character - we'll embed VTube Studio window here
character_placeholder = tk.Label(character_display, 
                                text="� Live2D Character Display\n\n" +
                                     "💫 Your anime assistant will appear here!\n" +
                                     "🎭 Open VTube Studio and load your character\n" +
                                     "🔗 Character will animate when speaking\n\n" +
                                     "Voice-to-Voice Interaction Ready! 🎤✨",
                                font=("Arial", 12), fg="#888888", bg="#000000",
                                justify=tk.CENTER)
character_placeholder.pack(expand=True)

# Character controls
control_frame = tk.Frame(character_viewport, bg="#1a1a1a")
control_frame.pack(fill=tk.X, pady=(5,0))

# VTube Studio connection button
vtube_btn = tk.Button(control_frame, text="🔗 Open VTube Studio Guide", 
                     command=lambda: webbrowser.open("https://store.steampowered.com/app/1325860/VTube_Studio/"),
                     bg="#4a90e2", fg="white", font=("Arial", 9))
vtube_btn.pack(side=tk.LEFT, padx=5)

# Character emotion controls
emotion_label = tk.Label(control_frame, text="😊 Emotions:", 
                        font=("Arial", 9), fg="#ffffff", bg="#1a1a1a")
emotion_label.pack(side=tk.LEFT, padx=(20,5))

def set_character_emotion(emotion):
    """Set character emotion directly"""
    try:
        if voice_assistant and voice_assistant.live2d and voice_assistant.live2d.connector:
            voice_assistant.live2d.connector.show_emotion(emotion, intensity=0.8)
            update_status(f"😊 Emotion set to: {emotion}")
        else:
            update_status("⚠️ Live2D not connected")
    except Exception as e:
        update_status(f"❌ Emotion error: {e}")

def update_connection_status():
    """Update Live2D connection status display"""
    try:
        if voice_assistant and voice_assistant.live2d and voice_assistant.live2d.connector:
            if voice_assistant.live2d.connector.connected:
                status_text = "✅ Live2D Connected - Character Ready!"
                character_placeholder.config(text="🎭 Live2D Character Active!\n\n" +
                                           "Your anime assistant is connected\n" +
                                           "and ready to respond with animations!\n\n" +
                                           "🎤 Speak or type to interact! ✨")
            else:
                status_text = "❌ Live2D Disconnected - Connect VTube Studio"
                character_placeholder.config(text="🌟 Live2D Character Display\n\n" +
                                           "💫 Your anime assistant will appear here!\n" +
                                           "🎭 Open VTube Studio and load your character\n" +
                                           "🔗 Character will animate when speaking\n\n" +
                                           "Voice-to-Voice Interaction Ready! 🎤✨")
        else:
            status_text = "⚠️ Live2D Not Available"
            character_placeholder.config(text="🌟 Live2D Character Display\n\n" +
                                       "💫 Your anime assistant will appear here!\n" +
                                       "🎭 Open VTube Studio and load your character\n" +
                                       "🔗 Character will animate when speaking\n\n" +
                                       "Voice-to-Voice Interaction Ready! 🎤✨")
            
        instructions_label.config(text=status_text)
    except Exception as e:
        instructions_label.config(text=f"❌ Status Error: {e}")
    
    # Schedule next update
    root.after(3000, update_connection_status)  # Update every 3 seconds

emotions = [("😊", "happy"), ("😢", "sad"), ("😮", "surprised"), ("🤔", "thinking"), ("😐", "neutral")]
for emoji, emotion in emotions:
    btn = tk.Button(control_frame, text=emoji, 
                   command=lambda e=emotion: set_character_emotion(e),
                   bg="#333333", fg="white", font=("Arial", 12), width=3)
    btn.pack(side=tk.LEFT, padx=2)

# Input frame
input_frame = tk.Frame(root, bg="#f0f8ff")
input_frame.pack(fill=tk.X, padx=10, pady=(0,10))

# Input entry
entry = tk.Entry(input_frame, width=50, font=("Arial", 11))
entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,5))

# Buttons
send_btn = tk.Button(input_frame, text="📤 Send", command=send_message, 
                    bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
send_btn.pack(side=tk.RIGHT, padx=2)

voice_btn = tk.Button(input_frame, text="🎤 Voice", command=voice_input,
                     bg="#2196F3", fg="white", font=("Arial", 10, "bold"))
voice_btn.pack(side=tk.RIGHT, padx=2)

settings_btn = tk.Button(input_frame, text="⚙️ Voice", command=show_voice_settings,
                        bg="#FF9800", fg="white", font=("Arial", 10, "bold"))
settings_btn.pack(side=tk.RIGHT, padx=2)

# Status frame
status_frame = tk.Frame(root, bg="#e8f4fd", height=30)
status_frame.pack(fill=tk.X)
status_frame.pack_propagate(False)

# Check AI and Live2D status
ai_status = "✅ AI Connected" if ai_client else "❌ AI Not Connected"
try:
    live2d_status = "✅ Live2D Ready" if (voice_assistant.live2d and voice_assistant.live2d.connector and voice_assistant.live2d.connector.connected) else "⚠️ Live2D Offline"
except:
    live2d_status = "⚠️ Live2D Offline"

status_label = tk.Label(status_frame, text=f"{ai_status} | {live2d_status}", 
                       font=("Arial", 9), bg="#e8f4fd", fg="#333")
status_label.pack(expand=True)

# Start connection status monitoring
update_connection_status()

# Bind Enter key to send message
root.bind("<Return>", lambda event: send_message())

# Cleanup on close
def on_closing():
    """Clean up resources when closing"""
    try:
        voice_assistant.cleanup()
    except:
        pass
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)

# Start the application
if __name__ == "__main__":
    root.mainloop()