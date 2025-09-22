# ai/voice.py
"""
Integrated voice system that combines TTS, STT, and Live2D animation.
Provides a unified interface for anime character voice interaction.
"""

from .tts import TextToSpeech
from .stt import SpeechToText
from ui.live2d import enhanced_connector
import threading
import time

class AnimeVoiceAssistant:
    def __init__(self, voice: str = "ja-JP-NanamiNeural"):
        """
        Initialize the integrated voice assistant.
        
        Args:
            voice: EdgeTTS voice to use (Japanese voices recommended)
        """
        self.tts = TextToSpeech(voice=voice)
        self.stt = SpeechToText()
        self.live2d = enhanced_connector
        
        # Voice settings
        self.voice_settings = {
            "rate": "+10%",
            "pitch": "+5Hz",
            "emotion_enabled": True,
            "live2d_sync": True
        }
        
        # Connect to Live2D if available
        self._connect_live2d()
    
    def _connect_live2d(self):
        """Attempt to connect to VTube Studio"""
        try:
            if self.live2d.ensure_connected():
                print("🎭 Live2D character connected!")
                # Start idle animations
                threading.Timer(1.0, self.live2d.connector.idle_animation).start()
            else:
                print("⚠️ Live2D not available - voice-only mode")
        except Exception as e:
            print(f"Live2D connection error: {e}")
    
    def speak_with_emotion(self, text: str, emotion: str = "neutral", block: bool = False):
        """
        Speak text with emotion and Live2D synchronization.
        
        Args:
            text: Text to speak
            emotion: 'happy', 'sad', 'surprised', 'thinking', 'neutral'
            block: Whether to wait for speech to finish
        """
        # Show emotion on character before speaking
        if self.voice_settings["live2d_sync"] and self.live2d.ensure_connected():
            self.live2d.connector.show_emotion(emotion, 0.7)
            time.sleep(0.2)  # Brief pause for emotion to register
        
        # Create callback for Live2D synchronization
        callback = None
        if self.voice_settings["live2d_sync"]:
            callback = self.live2d.speech_callback
        
        # Speak with anime style
        return self.tts.speak_with_style(
            text, 
            style_suffix=self._get_style_suffix(emotion),
            block=block,
            callback=callback
        )
    
    def _get_style_suffix(self, emotion: str) -> str:
        """Get appropriate English suffix with Japanese style"""
        suffixes = {
            "happy": "!",           # Excited English
            "sad": "...",           # Trailing off
            "surprised": "?!",      # Surprised English
            "thinking": "...",      # Thoughtful pause
            "neutral": ".",         # Normal English
        }
        return suffixes.get(emotion, ".")
    
    def listen_for_voice_command(self, timeout: int = 6) -> str:
        """
        Listen for voice input from user.
        
        Args:
            timeout: How long to listen for input
            
        Returns:
            Recognized text or empty string if nothing heard
        """
        # Show listening expression on character
        if self.voice_settings["live2d_sync"] and self.live2d.ensure_connected():
            self.live2d.connector.show_emotion("thinking", 0.5)
        
        try:
            text = self.stt.listen(timeout=timeout)
            
            # Return to neutral after listening
            if self.voice_settings["live2d_sync"] and self.live2d.ensure_connected():
                self.live2d.connector.show_emotion("neutral")
            
            return text
            
        except Exception as e:
            print(f"Voice recognition error: {e}")
            if self.voice_settings["live2d_sync"] and self.live2d.ensure_connected():
                self.live2d.connector.show_emotion("neutral")
            return ""
    
    def respond_with_ai_emotion(self, text: str, ai_response: str, block: bool = False):
        """
        Analyze AI response and speak with appropriate emotion.
        
        Args:
            text: User's input text
            ai_response: AI's response text
            block: Whether to wait for speech to finish
        """
        # Simple emotion detection based on response content
        emotion = self._detect_emotion_from_text(ai_response)
        
        return self.speak_with_emotion(ai_response, emotion, block)
    
    def _detect_emotion_from_text(self, text: str) -> str:
        """
        Subtle emotion detection based on text content.
        Only detects strong emotional indicators to avoid over-animation.
        
        Args:
            text: Text to analyze
            
        Returns:
            Detected emotion string
        """
        text_lower = text.lower()
        
        # Only detect strong positive emotions
        if any(word in text_lower for word in ['amazing', 'fantastic', 'incredible', 'awesome', 'wonderful', 'yay', 'hooray']):
            return "happy"
        
        # Only detect clear thinking/questioning
        elif text_lower.count('?') >= 2 or any(word in text_lower for word in ['hmm', 'let me think', 'consider', 'analyze']):
            return "thinking"
        
        # Only detect strong surprise
        elif any(word in text_lower for word in ['wow!', 'kyaa', 'incredible!', 'unbelievable!']) or text_lower.count('!') >= 2:
            return "surprised"
        
        # Only detect clear sadness/problems
        elif any(word in text_lower for word in ['error', 'failed', 'problem', 'unfortunately', 'sorry about']):
            return "sad"
        
        # Default to neutral for most responses (more natural)
        else:
            return "neutral"
    
    def set_voice(self, voice: str):
        """Change the TTS voice"""
        self.tts.set_voice(voice)
    
    def set_voice_settings(self, rate: str = None, pitch: str = None, emotion_enabled: bool = None, live2d_sync: bool = None):
        """
        Update voice settings.
        
        Args:
            rate: Speaking rate (e.g., "+20%", "-10%")
            pitch: Voice pitch (e.g., "+10%", "-5%")
            emotion_enabled: Whether to use emotion detection
            live2d_sync: Whether to sync with Live2D animations
        """
        if rate is not None:
            self.voice_settings["rate"] = rate
            self.tts.set_speaking_rate(rate)
        
        if pitch is not None:
            self.voice_settings["pitch"] = pitch
            self.tts.set_pitch(pitch)
        
        if emotion_enabled is not None:
            self.voice_settings["emotion_enabled"] = emotion_enabled
        
        if live2d_sync is not None:
            self.voice_settings["live2d_sync"] = live2d_sync
    
    def get_available_voices(self):
        """Get list of available Japanese voices"""
        return self.tts.get_available_voices()
    
    def test_voice(self):
        """Test the voice system with a sample phrase"""
        test_phrases = [
            ("こんにちは！", "happy"),
            ("お元気ですか？", "thinking"),
            ("ありがとうございます", "neutral")
        ]
        
        for phrase, emotion in test_phrases:
            print(f"Testing: {phrase} ({emotion})")
            self.speak_with_emotion(phrase, emotion, block=True)
            time.sleep(1)
    
    def cleanup(self):
        """Clean up resources"""
        try:
            self.tts.cleanup()
            if self.live2d.connector.connected:
                self.live2d.connector.close()
        except Exception as e:
            print(f"Cleanup error: {e}")

# Global voice assistant instance
voice_assistant = None

def get_voice_assistant(voice: str = "ja-JP-NanamiNeural") -> AnimeVoiceAssistant:
    """Get or create the global voice assistant instance"""
    global voice_assistant
    if voice_assistant is None:
        voice_assistant = AnimeVoiceAssistant(voice)
    return voice_assistant