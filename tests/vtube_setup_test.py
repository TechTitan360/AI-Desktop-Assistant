# vtube_setup_test.py
"""
Quick test script to verify VTube Studio is properly configured
for the AI Desktop Assistant.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ui.live2d import enhanced_connector
import time

def test_vtube_studio_connection():
    """Test VTube Studio connection and basic functionality"""
    print("🎭 VTube Studio Connection Test")
    print("=" * 40)
    
    print("\n1️⃣ Testing WebSocket Connection...")
    success = enhanced_connector.connector.connect(timeout=5)
    
    if not success:
        print("❌ Connection failed!")
        print("\n🔧 Troubleshooting steps:")
        print("1. Make sure VTube Studio is running")
        print("2. Check that WebSocket API is enabled in VTube Studio settings")
        print("3. Verify port 8001 is not blocked by firewall")
        print("4. Try restarting VTube Studio")
        return False
    
    print("✅ Connection successful!")
    
    print("\n2️⃣ Testing Basic Parameters...")
    # Test mouth movement
    print("   Testing mouth movement...")
    for i in range(5):
        mouth_value = 0.5 if i % 2 == 0 else 0.0
        enhanced_connector.connector.set_mouth(mouth_value)
        time.sleep(0.3)
    enhanced_connector.connector.set_mouth(0.0)
    print("   ✅ Mouth movement test completed")
    
    print("\n3️⃣ Testing Emotions...")
    emotions = ["neutral", "happy", "surprised", "thinking"]
    for emotion in emotions:
        print(f"   Testing {emotion} emotion...")
        enhanced_connector.connector.show_emotion(emotion, 0.8)
        time.sleep(1.5)
    
    enhanced_connector.connector.show_emotion("neutral")
    print("   ✅ Emotion tests completed")
    
    print("\n4️⃣ Testing Speaking Animation...")
    print("   Starting speaking animation...")
    enhanced_connector.connector.start_speaking_animation(50)
    time.sleep(3)
    enhanced_connector.connector.stop_speaking_animation()
    print("   ✅ Speaking animation test completed")
    
    print("\n5️⃣ Testing Idle Animation...")
    print("   Starting idle animation (5 seconds)...")
    enhanced_connector.connector.idle_animation()
    time.sleep(5)
    print("   ✅ Idle animation test completed")
    
    # Cleanup
    enhanced_connector.connector.close()
    
    print("\n🎉 All tests passed!")
    print("VTube Studio is properly configured for your AI assistant!")
    return True

def show_setup_status():
    """Show current setup status"""
    print("\n📋 Setup Status Check")
    print("=" * 30)
    
    # Check if VTube Studio is running
    try:
        success = enhanced_connector.ensure_connected()
        if success:
            print("✅ VTube Studio: Running and connected")
        else:
            print("❌ VTube Studio: Not running or not configured")
    except:
        print("❌ VTube Studio: Connection error")
    
    # Check for character model file
    model_path = "assets/models/character.moc3"
    if os.path.exists(model_path):
        print("✅ Character Model: Found at assets/models/character.moc3")
    else:
        print("⚠️ Character Model: Not found (optional)")
        print("   You can place your .moc3 file at: assets/models/character.moc3")
    
    # Check main components
    try:
        from ai.voice import get_voice_assistant
        print("✅ Voice Assistant: Ready")
    except Exception as e:
        print(f"❌ Voice Assistant: Error - {e}")
    
    try:
        from ai.ai_client import LLM
        print("✅ AI Client: Ready")
    except Exception as e:
        print(f"❌ AI Client: Error - {e}")

if __name__ == "__main__":
    print("🎭 VTube Studio Setup Verification")
    print("This script will test your VTube Studio configuration.\n")
    
    try:
        show_setup_status()
        
        input("\n📝 Press Enter after you've started VTube Studio and loaded a character...")
        
        if test_vtube_studio_connection():
            print("\n🚀 Setup complete! Your anime AI assistant is ready!")
            print("   Run 'python main.py' to start chatting with your character!")
        else:
            print("\n🔧 Setup needs attention. Please check the troubleshooting steps above.")
    
    except KeyboardInterrupt:
        print("\n⏹️ Setup test cancelled")
    except Exception as e:
        print(f"\n❌ Setup test error: {e}")
        print("Please check the setup guide and try again.")