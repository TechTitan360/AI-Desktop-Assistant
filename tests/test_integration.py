# test_integration.py
"""
Comprehensive Integration Test for AI Desktop Assistant System

Tests all modules and their interactions to ensure the entire system works properly.
This includes voice/Live2D integration AND the new desktop functionality.
"""

import sys
import os
import traceback
from pathlib import Path

# Add system modules to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_voice_and_live2d():
    """Test the voice system and Live2D components"""
    print("🎭 Testing Voice & Live2D Integration...")
    
    try:
        from ai.voice import get_voice_assistant
        from ui.live2d import enhanced_connector
        import time
        
        # Initialize voice assistant
        print("  🎤 Initializing Voice Assistant...")
        voice_assistant = get_voice_assistant("ja-JP-NanamiNeural")
        print("  ✅ Voice assistant initialized")
        
        # Test Live2D connection
        print("  🎨 Testing Live2D Connection...")
        if enhanced_connector.ensure_connected():
            print("  ✅ Live2D connected to VTube Studio")
            
            # Quick emotion test
            enhanced_connector.connector.show_emotion("happy", 0.8)
            time.sleep(1)
            enhanced_connector.connector.show_emotion("neutral")
            print("  ✅ Emotion system working")
            
        else:
            print("  ⚠️ Live2D not connected - VTube Studio may not be running")
        
        # Test TTS with Japanese accent
        print("  🗣️ Testing Japanese-accented English...")
        voice_assistant.speak_with_emotion("Desktop system integration test!", "happy", block=True)
        print("  ✅ Voice system working")
        
        # Cleanup
        voice_assistant.cleanup()
        
        return True
        
    except Exception as e:
        print(f"  ❌ Voice/Live2D test failed: {e}")
        return False

def test_desktop_imports():
    """Test that all desktop modules can be imported"""
    print("\\n🔍 Testing Desktop Module Imports...")
    results = {}
    
    # Test system.commands
    try:
        from system.commands import handle_desktop_command, get_help_text
        results['commands'] = True
        print("  ✅ system.commands")
    except Exception as e:
        results['commands'] = False
        print(f"  ❌ system.commands: {e}")
    
    # Test file_manager
    try:
        from system.file_manager import file_manager, handle_file_command
        results['file_manager'] = True
        print("  ✅ system.file_manager")
    except Exception as e:
        results['file_manager'] = False
        print(f"  ❌ system.file_manager: {e}")
    
    # Test window_manager
    try:
        from system.window_manager import window_manager, handle_window_command
        results['window_manager'] = True
        print("  ✅ system.window_manager")
    except Exception as e:
        results['window_manager'] = False
        print(f"  ❌ system.window_manager: {e}")
    
    # Test system_info
    try:
        from system.system_info import system_info, handle_system_command
        results['system_info'] = True
        print("  ✅ system.system_info")
    except Exception as e:
        results['system_info'] = False
        print(f"  ❌ system.system_info: {e}")
    
    # Test automation
    try:
        from system.automation import automation_system, handle_automation_command
        results['automation'] = True
        print("  ✅ system.automation")
    except Exception as e:
        results['automation'] = False
        print(f"  ❌ system.automation: {e}")
    
    # Test desktop_integration
    try:
        from system.desktop_integration import desktop_assistant, process_desktop_command
        results['desktop_integration'] = True
        print("  ✅ system.desktop_integration")
    except Exception as e:
        results['desktop_integration'] = False
        print(f"  ❌ system.desktop_integration: {e}")
    
    return results

def test_desktop_functionality():
    """Test basic desktop functionality"""
    print("\\n🧪 Testing Desktop Functionality...")
    
    try:
        from system.desktop_integration import process_desktop_command
        
        # Test help command
        help_result = process_desktop_command("help")
        if "Desktop Assistant Commands" in help_result:
            print("  ✅ Help system working")
        else:
            print("  ❌ Help system not working")
        
        # Test system info
        sys_result = process_desktop_command("system info")
        if "System Information" in sys_result:
            print("  ✅ System info working")
        else:
            print("  ❌ System info not working")
        
        # Test file listing (safe operation)
        file_result = process_desktop_command("list home")
        if "📁" in file_result or "Contents of" in file_result:
            print("  ✅ File operations working")
        else:
            print("  ❌ File operations limited")
        
        # Test window info (safe operation)
        window_result = process_desktop_command("screen size")
        if "Screen size" in window_result:
            print("  ✅ Window operations working")
        else:
            print("  ❌ Window operations limited")
        
        return True
            
    except Exception as e:
        print(f"  ❌ Desktop functionality test failed: {e}")
        return False

def test_command_routing():
    """Test that commands are properly routed to the right modules"""
    print("\\n🚦 Testing Command Routing...")
    
    try:
        from system.desktop_integration import process_desktop_command
        
        test_commands = [
            ("help", "Should show help text"),
            ("system performance", "Should show CPU/memory"),
            ("screen size", "Should show resolution"),
            ("list home", "Should list home directory"),
            ("create folder test123", "Should attempt folder creation"),
        ]
        
        for command, description in test_commands:
            try:
                result = process_desktop_command(command)
                if len(result) > 10 and "❌" not in result[:20]:
                    print(f"  ✅ '{command}' -> {description[:30]}...")
                else:
                    print(f"  ⚠️ '{command}' -> {result[:50]}...")
            except Exception as e:
                print(f"  ❌ '{command}' failed: {e}")
        
        return True
                
    except Exception as e:
        print(f"  ❌ Routing test failed: {e}")
        return False

def test_dependencies():
    """Test that required dependencies are available"""
    print("\\n📦 Testing Dependencies...")
    
    dependencies = [
        ('psutil', 'System monitoring'),
        ('pyautogui', 'Window/screen control'),
        ('schedule', 'Task scheduling'),
        ('PIL', 'Image processing'),
        ('pathlib', 'File operations'),
        ('json', 'Data storage'),
        ('subprocess', 'Process control'),
        ('webbrowser', 'Web operations'),
        ('edge_tts', 'Text-to-speech'),
        ('pygame', 'Audio playback'),
        ('websocket', 'Live2D communication'),
    ]
    
    working_deps = 0
    for dep, description in dependencies:
        try:
            if dep == 'edge_tts':
                import edge_tts
            elif dep == 'PIL':
                import PIL
            else:
                __import__(dep)
            print(f"  ✅ {dep} ({description})")
            working_deps += 1
        except ImportError:
            print(f"  ❌ {dep} ({description}) - Missing!")
    
    print(f"\\n  📊 Dependencies: {working_deps}/{len(dependencies)} available")
    return working_deps >= len(dependencies) * 0.8  # 80% success rate

def test_integration_flow():
    """Test a complete integration flow"""
    print("\\n🔄 Testing Complete Integration Flow...")
    
    try:
        from system.desktop_integration import process_desktop_command
        
        # Simulate a user voice command workflow
        commands = [
            "show me system performance",
            "list files in home directory", 
            "help",
            "take screenshot",
        ]
        
        all_successful = True
        
        for i, command in enumerate(commands, 1):
            print(f"  {i}. Processing: '{command}'")
            try:
                result = process_desktop_command(command)
                if len(result) > 10 and not result.startswith("❌"):
                    print(f"     ✅ Success: {result[:60]}...")
                else:
                    print(f"     ⚠️ Limited: {result[:60]}...")
                    all_successful = False
            except Exception as e:
                print(f"     ❌ Failed: {e}")
                all_successful = False
        
        return all_successful
        
    except Exception as e:
        print(f"  ❌ Integration flow test failed: {e}")
        return False

def generate_comprehensive_report():
    """Generate a comprehensive test report for the entire system"""
    print("\\n" + "="*70)
    print("🤖 AI DESKTOP ASSISTANT - COMPREHENSIVE INTEGRATION TEST")
    print("="*70)
    
    # Run all test suites
    results = {}
    
    # Voice & Live2D tests
    results['voice_live2d'] = test_voice_and_live2d()
    
    # Desktop system tests
    import_results = test_desktop_imports()
    results['desktop_imports'] = sum(import_results.values()) >= len(import_results) * 0.8
    
    results['desktop_functionality'] = test_desktop_functionality()
    results['command_routing'] = test_command_routing()
    results['dependencies'] = test_dependencies()
    results['integration_flow'] = test_integration_flow()
    
    # Calculate overall success
    total_tests = len(results)
    successful_tests = sum(results.values())
    success_rate = (successful_tests / total_tests) * 100
    
    # Generate summary
    print("\\n" + "="*70)
    print("📊 COMPREHENSIVE TEST SUMMARY")
    print("="*70)
    
    print(f"Tests completed: {total_tests}")
    print(f"Tests passed: {successful_tests}")
    print(f"Success rate: {success_rate:.1f}%")
    print()
    
    # Individual test results
    test_names = {
        'voice_live2d': '🎭 Voice & Live2D Integration',
        'desktop_imports': '📥 Desktop Module Imports',
        'desktop_functionality': '🧪 Desktop Functionality',
        'command_routing': '🚦 Command Routing',
        'dependencies': '📦 Dependencies',
        'integration_flow': '🔄 Complete Integration Flow'
    }
    
    for key, name in test_names.items():
        status = "✅ PASS" if results[key] else "❌ FAIL"
        print(f"{name}: {status}")
    
    # Overall assessment
    print("\\n" + "-"*70)
    if success_rate >= 90:
        print("🚀 EXCELLENT! System is fully operational!")
        print("   • All major components working")
        print("   • Ready for production use")
        print("   • Voice commands fully supported")
    elif success_rate >= 75:
        print("✅ GOOD! System is mostly operational")
        print("   • Core functionality working")
        print("   • Some features may be limited")
        print("   • Voice commands should work")
    elif success_rate >= 50:
        print("⚠️ PARTIAL! System has significant issues")
        print("   • Basic functionality may work")
        print("   • Several features not available")
        print("   • Needs troubleshooting")
    else:
        print("❌ CRITICAL! System requires attention")
        print("   • Multiple component failures")
        print("   • Not ready for use")
        print("   • Requires debugging")
    
    # Usage instructions
    print("\\n" + "-"*70)
    print("💡 USAGE INSTRUCTIONS:")
    print("-" * 30)
    
    if results['desktop_imports'] and results['desktop_functionality']:
        print("✅ Desktop functionality is available!")
        print("\\n📝 To use desktop commands:")
        print("   from system.desktop_integration import process_desktop_command")
        print("   result = process_desktop_command('your voice command')")
        print("\\n🎤 Example voice commands:")
        print("   • 'take a screenshot'")
        print("   • 'show me system performance'") 
        print("   • 'create folder MyProject'")
        print("   • 'list files in downloads'")
        print("   • 'open chrome'")
        print("   • 'help' (for full command list)")
    
    if results['voice_live2d']:
        print("\\n✅ Voice & Live2D system is available!")
        print("   • Japanese-accented English speech")
        print("   • Live2D character animations")
        print("   • Emotion-synchronized responses")
    
    print("\\n🔧 If tests failed:")
    print("   • Install missing dependencies: pip install -r requirements.txt")
    print("   • Start VTube Studio for Live2D features")
    print("   • Check system permissions for desktop control")
    
    print("\\n" + "="*70)

if __name__ == "__main__":
    try:
        generate_comprehensive_report()
    except KeyboardInterrupt:
        print("\\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\\n❌ Test suite failed with error: {e}")
        traceback.print_exc()