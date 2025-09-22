#!/usr/bin/env python3
"""
Test the improved text preprocessing for natural speech
"""

import sys
import os

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from ai.tts import TextToSpeech

def test_text_preprocessing():
    """Test the new text preprocessing improvements"""
    print("🗣️ Testing Text Preprocessing for Natural Speech")
    print("=" * 60)
    
    # Initialize TTS engine
    tts = TextToSpeech()
    
    # Test cases with problematic text
    test_cases = [
        # Over-dramatic expressions
        ("*giggles* That's AMAZING!!! *excited* I'm so happy happy happy!", "Over-dramatic with emotions"),
        
        # Emotion spelling
        ("I can help you with that *smiles* excited", "Emotion word at end"),
        
        # Action expressions
        ("*laughs loudly* *dances around* That's fantastic! *cheers*", "Multiple actions"),
        
        # Excessive punctuation
        ("Wow!!!! Really????", "Excessive punctuation"),
        
        # Mixed issues
        ("*blushes* Ummmm... I think that's really coool!!! *nervous* embarrassed", "Multiple issues combined"),
        
        # Japanese expressions
        ("Kyaaaa! That's so kawaii desu ne! *squeals*", "Japanese expressions"),
    ]
    
    print("\n🔧 Testing Text Preprocessing:")
    print("-" * 40)
    
    for i, (original, description) in enumerate(test_cases, 1):
        processed = tts._preprocess_text_for_speech(original)
        
        print(f"\n{i}. {description}")
        print(f"   Original:  '{original}'")
        print(f"   Processed: '{processed}'")
        
        # Check for improvements
        improvements = []
        if '*' not in processed:
            improvements.append("✅ Removed action expressions")
        if processed.count('!') <= 1:
            improvements.append("✅ Normalized punctuation")
        if processed.count('?') <= 1:
            improvements.append("✅ Normalized questions")
        if not any(word in processed.lower() for word in ['excited', 'happy', 'nervous', 'embarrassed']):
            improvements.append("✅ Removed emotion words")
        
        if improvements:
            for improvement in improvements:
                print(f"     {improvement}")
        else:
            print("     ⚠️ No major improvements detected")
    
    print("\n" + "=" * 60)
    print("✨ Text Preprocessing Test Complete!")
    print("\n💡 Key Improvements:")
    print("  • Removes action expressions like *giggles*, *dances*")
    print("  • Eliminates emotion words that get spelled out")
    print("  • Normalizes excessive punctuation (!!!, ???)")
    print("  • Converts anime expressions to pronounceable sounds")
    print("  • Reduces over-dramatic capitalizations")
    print("  • Makes speech sound more natural and conversational")

if __name__ == "__main__":
    test_text_preprocessing()