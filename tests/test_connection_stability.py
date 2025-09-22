#!/usr/bin/env python3
"""
VTube Studio Connection Stability Test

Tests the improved Live2D connection with rate limiting and error handling.
"""

import time
import sys
import os

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from ui.live2d import Live2DConnector

def test_connection_stability():
    """Test the stability of the VTube Studio connection"""
    print("🔧 Testing VTube Studio Connection Stability...")
    print("=" * 50)
    
    # Initialize connector
    connector = Live2DConnector()
    
    # Test 1: Basic Connection
    print("\n📡 Test 1: Basic Connection")
    if connector.connect():
        print("✅ Initial connection successful")
    else:
        print("❌ Initial connection failed")
        return False
    
    # Test 2: Connection Health Check
    print("\n🏥 Test 2: Connection Health Check")
    if connector.is_connection_healthy():
        print("✅ Connection is healthy")
    else:
        print("❌ Connection health check failed")
    
    # Test 3: Rapid Parameter Updates (Stress Test)
    print("\n⚡ Test 3: Rapid Parameter Updates (10 seconds)")
    start_time = time.time()
    success_count = 0
    total_attempts = 0
    
    while time.time() - start_time < 10:
        params = {
            "ParamMouthOpenY": 0.5,
            "ParamEyeLOpen": 1.0,
            "ParamEyeROpen": 1.0,
        }
        
        if connector._send_multiple_parameters(params):
            success_count += 1
        total_attempts += 1
        
        time.sleep(0.1)  # 10 FPS
    
    success_rate = (success_count / total_attempts) * 100 if total_attempts > 0 else 0
    print(f"📊 Success Rate: {success_rate:.1f}% ({success_count}/{total_attempts})")
    
    if success_rate >= 90:
        print("✅ Stress test passed!")
    else:
        print("⚠️ Stress test showed connection issues")
    
    # Test 4: Long-running Animation Test
    print("\n🎭 Test 4: Long-running Animation (15 seconds)")
    print("Starting speaking animation...")
    
    connector.start_speaking_animation(text_length=100)
    
    # Monitor connection health during animation
    animation_start = time.time()
    health_checks = []
    
    while time.time() - animation_start < 15:
        health_checks.append(connector.is_connection_healthy())
        time.sleep(1)
    
    connector.stop_speaking_animation()
    
    healthy_count = sum(health_checks)
    health_rate = (healthy_count / len(health_checks)) * 100
    
    print(f"📊 Connection Health During Animation: {health_rate:.1f}% ({healthy_count}/{len(health_checks)})")
    
    if health_rate >= 80:
        print("✅ Animation stability test passed!")
    else:
        print("⚠️ Animation caused connection instability")
    
    # Test 5: Emotion Changes
    print("\n😊 Test 5: Emotion Expression Test")
    emotions = ["happy", "sad", "surprised", "neutral"]
    
    for emotion in emotions:
        print(f"  Setting emotion: {emotion}")
        connector.show_emotion(emotion, intensity=0.8)
        time.sleep(2)
        
        if not connector.is_connection_healthy():
            print(f"  ❌ Connection lost during {emotion} emotion")
            break
    else:
        print("✅ All emotions applied successfully!")
    
    # Clean up
    print("\n🧹 Cleaning up...")
    connector.close()
    
    print("\n" + "=" * 50)
    print("🎉 Connection stability test completed!")
    print("\n💡 Key improvements:")
    print("  • Rate limiting: 100ms minimum between sends")
    print("  • Connection retry logic with progressive backoff")
    print("  • Parameter change detection to reduce redundant sends")
    print("  • Health monitoring and automatic reconnection")
    print("  • Optimized animation frame rates")
    
    return True

if __name__ == "__main__":
    try:
        test_connection_stability()
    except KeyboardInterrupt:
        print("\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()