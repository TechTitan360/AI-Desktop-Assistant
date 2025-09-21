# demo_english_japanese_accent.py
"""
Demo script showing English text spoken with Japanese accent.
"""

from ai.voice import get_voice_assistant
import time

def demo_english_japanese_accent():
    """Demo the English with Japanese accent feature"""
    print("🎌 Demo: English Text with Japanese Accent")
    print("=" * 50)
    
    # Initialize voice assistant
    voice_assistant = get_voice_assistant("ja-JP-NanamiNeural")
    
    # Demo phrases that sound cute with Japanese accent
    demo_phrases = [
        ("Hello! I am your anime assistant!", "happy"),
        ("Nice to meet you! Let's be friends!", "happy"),
        ("That's so cool! Sugoi desu ne!", "surprised"),
        ("Hmm... let me think about that...", "thinking"),
        ("I'm sorry, I don't understand that.", "sad"),
        ("Thank you so much! You're very kind!", "happy"),
        ("Goodbye! See you later! Mata ne!", "happy")
    ]
    
    print("\n🎤 Playing demo phrases...")
    print("Listen how Japanese voices pronounce English text with cute accent!\n")
    
    for i, (phrase, emotion) in enumerate(demo_phrases, 1):
        print(f"{i}. [{emotion.upper()}] {phrase}")
        voice_assistant.speak_with_emotion(phrase, emotion, block=True)
        time.sleep(1)
    
    print("\n✨ Demo completed!")
    print("Your anime assistant now speaks English with kawaii Japanese accent!")
    
    # Cleanup
    voice_assistant.cleanup()

if __name__ == "__main__":
    try:
        demo_english_japanese_accent()
    except KeyboardInterrupt:
        print("\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")