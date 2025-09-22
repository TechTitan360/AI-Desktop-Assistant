"""
Desktop Integration Module for AI Assistant

This module provides a unified interface for all desktop functionality,
integrating file management, window control, system monitoring, and automation.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional

# Add the system modules to the path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Import all our enhanced modules
try:
    from system.commands import handle_desktop_command
    from system.file_manager import file_manager
    from system.window_manager import window_manager
    from system.system_info import system_info
    from system.automation import automation_system
except ImportError as e:
    print(f"Warning: Could not import some system modules: {e}")

class DesktopAssistant:
    """Main desktop assistant class that coordinates all functionality"""
    
    def __init__(self):
        self.initialized = False
        self.available_modules = []
        self.initialize_modules()
    
    def initialize_modules(self):
        """Initialize all available modules"""
        try:
            # Check which modules are available
            if 'file_manager' in globals():
                self.available_modules.append('file_manager')
            
            if 'window_manager' in globals():
                self.available_modules.append('window_manager')
                
            if 'system_info' in globals():
                self.available_modules.append('system_info')
                
            if 'automation_system' in globals():
                self.available_modules.append('automation')
            
            self.initialized = True
            print(f"✅ Desktop Assistant initialized with modules: {', '.join(self.available_modules)}")
            
        except Exception as e:
            print(f"❌ Failed to initialize desktop assistant: {e}")
    
    def execute_command(self, user_input: str) -> str:
        """Main command execution method"""
        if not self.initialized:
            return "❌ Desktop Assistant not properly initialized"
        
        try:
            # Use the smart command router
            result = handle_desktop_command(user_input)
            return result
            
        except Exception as e:
            return f"❌ Command execution failed: {e}"
    
    def get_status(self) -> str:
        """Get status of all modules"""
        if not self.initialized:
            return "❌ Desktop Assistant not initialized"
        
        status = "🤖 **Desktop Assistant Status:**\\n\\n"
        
        # File Manager
        if 'file_manager' in self.available_modules:
            status += "📁 **File Manager**: ✅ Active\\n"
            status += f"   Common locations available: {len(file_manager.common_locations)}\\n"
        else:
            status += "📁 **File Manager**: ❌ Unavailable\\n"
        
        # Window Manager
        if 'window_manager' in self.available_modules:
            status += "🪟 **Window Manager**: ✅ Active\\n"
            try:
                screen_size = window_manager.get_screen_size()
                status += f"   {screen_size.split(': ')[1]}\\n"
            except:
                status += "   Screen info unavailable\\n"
        else:
            status += "🪟 **Window Manager**: ❌ Unavailable\\n"
        
        # System Info
        if 'system_info' in self.available_modules:
            status += "💻 **System Monitor**: ✅ Active\\n"
            try:
                perf = system_info.get_system_performance()
                # Extract just the performance summary
                perf_lines = perf.split('\\n')[1:4]  # Get CPU, Memory, Disk lines
                for line in perf_lines:
                    if line.strip():
                        status += f"   {line.strip()}\\n"
            except:
                status += "   Performance data unavailable\\n"
        else:
            status += "💻 **System Monitor**: ❌ Unavailable\\n"
        
        # Automation
        if 'automation' in self.available_modules:
            status += "⚙️ **Automation**: ✅ Active\\n"
            try:
                task_count = len(automation_system.tasks)
                macro_count = len(automation_system.macros)
                scheduler_status = "Running" if automation_system.running else "Stopped"
                status += f"   Tasks: {task_count}, Macros: {macro_count}\\n"
                status += f"   Scheduler: {scheduler_status}\\n"
            except:
                status += "   Automation data unavailable\\n"
        else:
            status += "⚙️ **Automation**: ❌ Unavailable\\n"
        
        return status
    
    def get_capabilities(self) -> str:
        """Return a summary of all available capabilities"""
        capabilities = """🚀 **AI Desktop Assistant Capabilities**

📁 **File & Folder Management:**
• Create, delete, move, copy files and folders
• Search files by name, type, or content
• Organize downloads automatically
• List directory contents
• Get detailed file information
• Create project structures

🪟 **Window & Screen Control:**
• Take screenshots (full screen or regions)
• Control mouse (click, scroll, position)
• Simulate keyboard input and shortcuts
• Find images on screen
• Manage windows (list, switch, minimize)
• Lock screen and desktop control

💻 **System Monitoring:**
• CPU, memory, disk usage
• Network status and speed tests
• Battery information (laptops)
• Temperature monitoring
• Running processes
• System uptime and performance

⚙️ **Task Automation:**
• Schedule recurring tasks
• Create custom macros
• Automate mouse and keyboard actions
• System maintenance tasks
• Backup operations
• Health monitoring

🚀 **Application Control:**
• Launch applications by name
• Web searches and media playback
• System command execution
• Cross-platform compatibility

💡 **Smart Features:**
• Natural language command processing
• Context-aware responses
• Error handling and recovery
• Persistent task storage
• Real-time system monitoring
"""
        
        return capabilities
    
    def quick_demo(self) -> str:
        """Run a quick demonstration of capabilities"""
        demo_results = []
        
        demo_results.append("🎬 **Desktop Assistant Demo**\\n")
        
        # Test system info
        if 'system_info' in self.available_modules:
            try:
                perf = system_info.get_system_performance()
                demo_results.append("✅ System monitoring working")
            except Exception as e:
                demo_results.append(f"❌ System monitoring: {e}")
        
        # Test file operations
        if 'file_manager' in self.available_modules:
            try:
                home_list = file_manager.list_directory("home")
                if "📁" in home_list:
                    demo_results.append("✅ File management working")
                else:
                    demo_results.append("⚠️ File management limited")
            except Exception as e:
                demo_results.append(f"❌ File management: {e}")
        
        # Test window operations
        if 'window_manager' in self.available_modules:
            try:
                screen_size = window_manager.get_screen_size()
                if "Screen size" in screen_size:
                    demo_results.append("✅ Window management working")
                else:
                    demo_results.append("⚠️ Window management limited")
            except Exception as e:
                demo_results.append(f"❌ Window management: {e}")
        
        # Test automation
        if 'automation' in self.available_modules:
            try:
                task_list = automation_system.list_tasks()
                demo_results.append("✅ Automation system working")
            except Exception as e:
                demo_results.append(f"❌ Automation: {e}")
        
        demo_results.append("\\n🎯 **Ready for voice commands!**")
        
        return "\\n".join(demo_results)

# Global desktop assistant instance
desktop_assistant = DesktopAssistant()

# Main function for external use
def process_desktop_command(user_input: str) -> str:
    """
    Main entry point for desktop commands from the AI system.
    This is what gets called by the AI when processing user voice commands.
    """
    return desktop_assistant.execute_command(user_input)

def get_desktop_status() -> str:
    """Get current desktop assistant status"""
    return desktop_assistant.get_status()

def get_desktop_capabilities() -> str:
    """Get list of all desktop capabilities"""
    return desktop_assistant.get_capabilities()

def run_desktop_demo() -> str:
    """Run a quick demo of desktop functionality"""
    return desktop_assistant.quick_demo()

# Test function for development
if __name__ == "__main__":
    print("🤖 Testing Desktop Assistant...")
    print(desktop_assistant.get_status())
    print("\\n" + "="*50 + "\\n")
    print(desktop_assistant.quick_demo())