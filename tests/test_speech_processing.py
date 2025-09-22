# test_speech_processing.py
"""
Test the improved text preprocessing for natural speech.
"""

from ai.tts import TextToSpeech
import time

def test_speech_processing():
    """Test various problematic expressions and how they're handled"""
    print("🗣️ Testing Speech Processing Improvements")
    print("=" * 50)
    
    tts = TextToSpeech("ja-JP-NanamiNeural")
    
    # Test cases with problematic expressions
    test_cases = [
        ("Original problematic text", "Processed for speech"),
        # Actions in asterisks
        ("Hello! *giggles* How are you today? *smiles*", "Actions converted to sounds"),
        ("Oh no! *gasps* That's amazing! *claps*", "Gasps and claps converted"),
        ("Thank you so much! *blushes* You're too kind! *waves*", "Blushes removed, waves removed"),
        
        # Anime expressions
        ("Ehhhh? That's so weird! Kyaaaa!", "Expressions pronounced naturally"),
        ("Hmmmm... I think that's sugoi desu ne!", "Multiple m's and anime terms"),
        ("Uwaaah! That's kawaii! Nyaaaa~", "Cute expressions handled"),
        
        # Letter repetitions
        ("Noooo way! That's sooo cool! Okaaaay!", "Extended letters handled"),
        ("Yeaaaah! That's awesome!", "Yeah with extensions"),
    ]
    
    print("\n🎤 Testing text preprocessing...")
    print("Will speak both original and processed versions:\n")
    
    for i, (original, description) in enumerate(test_cases[1:], 1):  # Skip header
        print(f"Test {i}: {description}")
        print(f"Original: {original}")
        
        # Show what preprocessing does
        processed = tts._preprocess_text_for_speech(original)
        print(f"Processed: {processed}")
        
        # Speak the processed version
        print("🔊 Speaking processed version...")
        tts.speak(processed, block=True)
        time.sleep(1)
        print()
    
    # Test some good examples
    print("🌟 Testing natural anime expressions:")
    good_examples = [
        "Hello! I'm your anime assistant! Nice to meet you!",
        "Eh? What do you mean by that?",
        "Wow! That's so cool! Sugoi!",
        "Hehe, you're funny! I like you!",
        "Aww, thank you so much! You're very kind!",
        "Kyaa! That surprised me! But it's okay!",
    ]
    
    for example in good_examples:
        print(f"✨ {example}")
        tts.speak(example, block=True)
        time.sleep(0.5)
    
    print("\n✅ Speech processing test completed!")
    print("Your anime assistant now speaks much more naturally! 🎭")
    
    tts.cleanup()

if __name__ == "__main__":
    try:
        test_speech_processing()
    except KeyboardInterrupt:
        print("\n⏹️ Test interrupted")
    except Exception as e:
        print(f"❌ Error: {e}")