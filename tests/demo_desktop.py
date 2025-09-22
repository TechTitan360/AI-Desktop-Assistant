"""
Desktop Assistant Demo Script

Quick demonstration of the enhanced desktop functionality for the AI Assistant.
Shows off file management, system monitoring, window control, and automation features.
"""

import sys
import time
from pathlib import Path

# Add system modules to path
sys.path.insert(0, str(Path(__file__).parent))

def run_demo():
    """Run a comprehensive demo of desktop functionality"""
    print("🚀 AI Desktop Assistant - Feature Demonstration")
    print("=" * 50)
    
    try:
        from system.desktop_integration import process_desktop_command, get_desktop_status
        
        print("\\n📊 System Status:")
        status = get_desktop_status()
        print(status)
        
        print("\\n" + "=" * 50)
        print("🎭 DESKTOP FUNCTIONALITY DEMO")
        print("=" * 50)
        
        # Demo commands to showcase
        demo_commands = [
            # System Information
            ("System Performance", "show me system performance"),
            ("CPU Information", "cpu info"),
            ("Memory Status", "memory status"),
            ("Network Information", "network info"),
            
            # File Operations
            ("List Home Directory", "list home directory"),
            ("List Downloads", "list downloads"),
            ("File Search Demo", "search *.txt in documents"),
            
            # Window Operations  
            ("Screen Resolution", "what's my screen size"),
            ("Mouse Position", "where is my mouse"),
            
            # Application Control
            ("Open Calculator", "open calculator"),
            ("Open Notepad", "launch notepad"),
            ("Search Web", "search for python programming"),
            
            # Help System
            ("Show Help", "help me with commands"),
        ]
        
        for i, (description, command) in enumerate(demo_commands, 1):
            print(f"\\n{i:2d}. 🎯 {description}")
            print(f"    💬 Voice Command: '{command}'")
            print(f"    🤖 Assistant Response:")
            
            try:
                result = process_desktop_command(command)
                # Format the response nicely
                lines = result.split('\\n')
                for line in lines[:10]:  # Show first 10 lines
                    if line.strip():
                        print(f"        {line}")
                
                if len(lines) > 10:
                    print(f"        ... ({len(lines) - 10} more lines)")
                    
            except Exception as e:
                print(f"        ❌ Error: {e}")
            
            # Small delay between commands for readability
            time.sleep(0.5)
        
        print("\\n" + "=" * 50)
        print("🎉 Demo Complete!")
        print("=" * 50)
        
        print("\\n💡 Key Features Demonstrated:")
        print("   ✅ Natural language command processing")
        print("   ✅ System monitoring and information")
        print("   ✅ File and folder management")
        print("   ✅ Window and screen control")
        print("   ✅ Application launching")
        print("   ✅ Web search integration")
        print("   ✅ Comprehensive help system")
        
        print("\\n🎤 Voice Integration Ready!")
        print("   • These commands work with voice input")
        print("   • Natural language understanding")
        print("   • Context-aware responses")
        print("   • Safe operation with confirmations")
        
        print("\\n🚀 Next Steps:")
        print("   1. Run the main application: python main.py")
        print("   2. Use voice commands naturally")
        print("   3. Enjoy your AI Desktop Assistant!")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("\\n🔧 To fix this:")
        print("   1. Install requirements: pip install -r requirements.txt")
        print("   2. Check Python environment")
        print("   3. Run from project root directory")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

def quick_test():
    """Quick test of core functionality"""
    print("⚡ Quick Desktop Assistant Test")
    print("-" * 30)
    
    try:
        from system.desktop_integration import process_desktop_command
        
        # Essential tests
        tests = [
            ("Help System", "help"),
            ("System Info", "system info"),
            ("File Listing", "list home"),
        ]
        
        for name, command in tests:
            print(f"\\n🧪 Testing {name}...")
            result = process_desktop_command(command)
            
            if len(result) > 20 and not result.startswith("❌"):
                print(f"   ✅ {name} working")
            else:
                print(f"   ⚠️ {name} limited: {result[:50]}...")
        
        print("\\n✅ Quick test completed!")
        
    except Exception as e:
        print(f"❌ Quick test failed: {e}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="AI Desktop Assistant Demo")
    parser.add_argument("--quick", action="store_true", help="Run quick test only")
    args = parser.parse_args()
    
    try:
        if args.quick:
            quick_test()
        else:
            run_demo()
            
    except KeyboardInterrupt:
        print("\\n⏹️ Demo interrupted by user")
        
    except Exception as e:
        print(f"\\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()