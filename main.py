from ai.ai_client import LLM
from ai.voice import get_voice_assistant
import os
from dotenv import load_dotenv
import sys

# Load environment variables from .env file
load_dotenv()

# Check for PySide6 availability
try:
    import PySide6
    print("✅ PySide6 detected - Modern UI ready!")
except ImportError:
    print("❌ PySide6 not found!")
    print("💡 Install PySide6 to run the application: pip install PySide6")
    print("🚫 This application requires PySide6 to run.")
    sys.exit(1)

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

# Initialize desktop functionality
def initialize_desktop():
    """Initialize desktop assistant functionality"""
    try:
        from system.desktop_integration import process_desktop_command, get_desktop_status
        return process_desktop_command, get_desktop_status
    except ImportError as e:
        print(f"Desktop functionality not available: {e}")
        return None, None

def main():
    """Main application entry point"""
    print("🚀 Starting AI Desktop Assistant with PySide6...")
    
    # Initialize components
    ai_client = initialize_ai()
    voice_assistant = get_voice_assistant()
    process_desktop_command, get_desktop_status = initialize_desktop()
    
    # Status report
    if ai_client:
        print("✅ AI client initialized")
    else:
        print("⚠️ AI client not available - check NVIDIA_API_KEY")
    
    if voice_assistant:
        print("✅ Voice assistant ready")
    else:
        print("⚠️ Voice assistant not available")
        
    if process_desktop_command:
        print("✅ Desktop integration ready")
    else:
        print("⚠️ Desktop integration limited")
    
    # Launch PySide6 UI
    try:
        from ui.app_ui import run_app
        print("🎨 Launching modern PySide6 interface...")
        run_app()
    except Exception as e:
        print(f"❌ Failed to start PySide6 UI: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()