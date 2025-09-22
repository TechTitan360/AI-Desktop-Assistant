# system/commands.py - Enhanced Desktop Assistant Commands
import webbrowser
import subprocess
import platform
import shlex
from typing import Tuple

# Import our enhanced system modules
try:
    from .file_manager import handle_file_command
    from .window_manager import handle_window_command
    from .system_info import handle_system_command
    from .automation import handle_automation_command
except ImportError:
    # Fallback if modules not available
    def handle_file_command(command: str, *args) -> str:
        return "❌ File management module not available"
    
    def handle_window_command(command: str, *args) -> str:
        return "❌ Window management module not available"
    
    def handle_system_command(command: str, *args) -> str:
        return "❌ System info module not available"
    
    def handle_automation_command(command: str, *args) -> str:
        return "❌ Automation module not available"

def process_smart_command(user_input: str) -> str:
    """
    Smart command router that analyzes user input and routes to appropriate handler.
    This is the main entry point for all desktop functionality.
    """
    user_input = user_input.lower().strip()
    
    # File management commands
    if any(keyword in user_input for keyword in [
        "create file", "new file", "create folder", "new folder", 
        "delete", "move", "copy", "search", "find", "list", "show",
        "organize downloads", "file info", "create project"
    ]):
        return route_file_command(user_input)
    
    # Window management commands
    elif any(keyword in user_input for keyword in [
        "screenshot", "capture", "click", "type", "press", "key",
        "mouse", "scroll", "window", "minimize", "lock screen"
    ]):
        return route_window_command(user_input)
    
    # System information commands
    elif any(keyword in user_input for keyword in [
        "system info", "cpu", "memory", "ram", "disk", "storage",
        "network", "battery", "temperature", "processes", "uptime",
        "internet", "performance", "software"
    ]):
        return route_system_command(user_input)
    
    # Automation commands
    elif any(keyword in user_input for keyword in [
        "schedule", "automation", "task", "macro", "create task",
        "run task", "create macro", "run macro"
    ]):
        return route_automation_command(user_input)
    
    # Legacy app opening and web search
    elif any(keyword in user_input for keyword in [
        "open", "launch", "start", "run"
    ]):
        return route_app_command(user_input)
    
    # Music/video search
    elif any(keyword in user_input for keyword in [
        "play", "music", "song", "video"
    ]):
        return route_media_command(user_input)
    
    # System commands
    elif "command" in user_input or "execute" in user_input:
        return route_system_exec_command(user_input)
    
    else:
        return route_general_command(user_input)

def route_file_command(user_input: str) -> str:
    """Route file management commands"""
    try:
        # Extract command and arguments
        if "create file" in user_input:
            parts = user_input.replace("create file", "").strip().split()
            return handle_file_command("create file", *parts)
        
        elif "create folder" in user_input or "new folder" in user_input:
            parts = user_input.replace("create folder", "").replace("new folder", "").strip().split()
            return handle_file_command("create folder", *parts)
        
        elif "delete" in user_input:
            parts = user_input.replace("delete", "").strip().split()
            return handle_file_command("delete", *parts)
        
        elif "move" in user_input:
            parts = user_input.replace("move", "").strip().split()
            return handle_file_command("move", *parts)
        
        elif "copy" in user_input:
            parts = user_input.replace("copy", "").strip().split()
            return handle_file_command("copy", *parts)
        
        elif "search" in user_input or "find" in user_input:
            parts = user_input.replace("search", "").replace("find", "").strip().split()
            return handle_file_command("search", *parts)
        
        elif "list" in user_input or "show" in user_input:
            parts = user_input.replace("list", "").replace("show", "").strip().split()
            return handle_file_command("list", *parts)
        
        elif "organize downloads" in user_input:
            return handle_file_command("organize downloads")
        
        elif "file info" in user_input or "info" in user_input:
            parts = user_input.replace("file info", "").replace("info", "").strip().split()
            return handle_file_command("info", *parts)
        
        elif "create project" in user_input:
            parts = user_input.replace("create project", "").strip().split()
            return handle_file_command("create project", *parts)
        
        else:
            return handle_file_command(user_input)
            
    except Exception as e:
        return f"❌ File command error: {e}"

def route_window_command(user_input: str) -> str:
    """Route window management commands"""
    try:
        if "screenshot" in user_input or "capture" in user_input:
            parts = user_input.replace("screenshot", "").replace("capture", "").strip().split()
            return handle_window_command("screenshot", *parts)
        
        elif "click" in user_input:
            parts = user_input.replace("click", "").strip().split()
            return handle_window_command("click", *parts)
        
        elif "type" in user_input:
            text = user_input.replace("type", "").strip()
            return handle_window_command("type", text)
        
        elif "press" in user_input or "key" in user_input:
            parts = user_input.replace("press", "").replace("key", "").strip().split()
            return handle_window_command("press", *parts)
        
        elif "scroll" in user_input:
            parts = user_input.replace("scroll", "").strip().split()
            return handle_window_command("scroll", *parts)
        
        elif "list windows" in user_input or "active windows" in user_input:
            return handle_window_command("list windows")
        
        elif "switch window" in user_input or "switch to" in user_input:
            parts = user_input.replace("switch window", "").replace("switch to", "").strip().split()
            return handle_window_command("switch window", *parts)
        
        elif "minimize all" in user_input or "show desktop" in user_input:
            return handle_window_command("minimize all")
        
        elif "lock screen" in user_input:
            return handle_window_command("lock screen")
        
        else:
            return handle_window_command(user_input)
            
    except Exception as e:
        return f"❌ Window command error: {e}"

def route_system_command(user_input: str) -> str:
    """Route system information commands"""
    try:
        if "system info" in user_input or "basic info" in user_input:
            return handle_system_command("basic info")
        
        elif "cpu" in user_input:
            return handle_system_command("cpu")
        
        elif "memory" in user_input or "ram" in user_input:
            return handle_system_command("memory")
        
        elif "disk" in user_input or "storage" in user_input:
            return handle_system_command("disk")
        
        elif "network" in user_input:
            return handle_system_command("network")
        
        elif "battery" in user_input:
            return handle_system_command("battery")
        
        elif "temperature" in user_input:
            return handle_system_command("temperature")
        
        elif "processes" in user_input:
            parts = user_input.replace("processes", "").strip().split()
            return handle_system_command("processes", *parts)
        
        elif "uptime" in user_input:
            return handle_system_command("uptime")
        
        elif "internet" in user_input or "connection" in user_input:
            return handle_system_command("internet")
        
        elif "performance" in user_input:
            return handle_system_command("performance")
        
        elif "software" in user_input or "programs" in user_input:
            return handle_system_command("software")
        
        else:
            return handle_system_command(user_input)
            
    except Exception as e:
        return f"❌ System command error: {e}"

def route_automation_command(user_input: str) -> str:
    """Route automation commands"""
    try:
        if "start scheduler" in user_input:
            return handle_automation_command("start scheduler")
        
        elif "stop scheduler" in user_input:
            return handle_automation_command("stop scheduler")
        
        elif "create task" in user_input:
            parts = user_input.replace("create task", "").strip().split()
            return handle_automation_command("create task", *parts)
        
        elif "create macro" in user_input:
            parts = user_input.replace("create macro", "").strip().split()
            return handle_automation_command("create macro", *parts)
        
        elif "run task" in user_input:
            parts = user_input.replace("run task", "").strip().split()
            return handle_automation_command("run task", *parts)
        
        elif "run macro" in user_input:
            parts = user_input.replace("run macro", "").strip().split()
            return handle_automation_command("run macro", *parts)
        
        elif "list tasks" in user_input:
            return handle_automation_command("list tasks")
        
        elif "list macros" in user_input:
            return handle_automation_command("list macros")
        
        else:
            return handle_automation_command(user_input)
            
    except Exception as e:
        return f"❌ Automation command error: {e}"

def route_app_command(user_input: str) -> str:
    """Route application opening commands"""
    # Extract app name
    for keyword in ["open", "launch", "start", "run"]:
        if keyword in user_input:
            app_name = user_input.replace(keyword, "").strip()
            return open_app(app_name)
    
    return "❌ Could not determine app to open"

def route_media_command(user_input: str) -> str:
    """Route media playing commands"""
    for keyword in ["play", "music", "song", "video"]:
        if keyword in user_input:
            query = user_input.replace(keyword, "").strip()
            return play_song_web(query)
    
    return "❌ Could not determine media to play"

def route_system_exec_command(user_input: str) -> str:
    """Route system execution commands"""
    for keyword in ["command", "execute", "run command"]:
        if keyword in user_input:
            cmd = user_input.replace(keyword, "").strip()
            return system_command(cmd)
    
    return "❌ Could not determine command to execute"

def route_general_command(user_input: str) -> str:
    """Handle general commands that don't fit other categories"""
    # Try to infer what the user wants
    if any(word in user_input for word in ["help", "what can you do", "commands"]):
        return get_help_text()
    
    # Default fallback - web search
    return web_search(user_input)

def get_help_text() -> str:
    """Return comprehensive help text for all available commands"""
    return '''🤖 **AI Desktop Assistant Commands**

📁 **File Management:**
• Create file/folder: "create file test.txt" or "new folder MyFolder"
• Delete: "delete filename.txt"
• Move/Copy: "move file.txt destination/" or "copy file.txt backup/"
• Search: "search documents" or "find *.pdf in downloads"
• List: "list documents" or "show desktop"
• Organize: "organize downloads"
• Project: "create project MyApp python"

🪟 **Window Control:**
• Screenshot: "screenshot" or "capture screen"
• Click: "click 100 200" (coordinates)
• Type: "type hello world"
• Key press: "press enter" or "ctrl+c"
• Windows: "list windows" or "switch to chrome"
• Desktop: "minimize all" or "show desktop"

💻 **System Info:**
• Basic: "system info" or "cpu info" or "memory status"
• Hardware: "disk space" or "battery" or "temperature"
• Network: "network info" or "internet speed"
• Performance: "performance" or "running processes"

⚙️ **Automation:**
• Schedule: "create task backup screenshot daily 14:30"
• Macro: "create macro test" (with action sequence)
• Run: "run task backup" or "run macro test"
• Manage: "list tasks" or "enable/disable task name"

🚀 **Applications:**
• Open: "open chrome" or "launch spotify"
• Music: "play despacito" (opens YouTube)
• Command: "execute notepad" (run system command)

💡 **Examples:**
• "take a screenshot and save as project"
• "show me cpu usage and memory"
• "create a folder called Projects in documents"
• "search for pdf files in downloads"
• "switch to chrome window"
'''

def web_search(query: str) -> str:
    """Fallback web search for unrecognized commands"""
    try:
        encoded_query = query.replace(" ", "+")
        webbrowser.open(f"https://www.google.com/search?q={encoded_query}")
        return f"🔍 Searched the web for: {query}"
    except Exception as e:
        return f"❌ Failed to search: {e}"

# Original functions maintained for compatibility
def open_app(app_name: str) -> str:
    """
    Try to open common apps by name; fallback to web search.
    Returns a human-readable status message.
    """
    name = app_name.lower().strip()
    system = platform.system()

    try:
        # Browser
        if "chrome" in name or "google chrome" in name:
            if system == "Windows":
                subprocess.Popen(["start", "chrome"], shell=True)
            else:
                webbrowser.open("https://www.google.com")
            return "✅ Opened Chrome."

        # Spotify
        if "spotify" in name:
            if system == "Windows":
                # Try typical path; may vary per user
                try:
                    subprocess.Popen([r"C:\Users\%USERNAME%\AppData\Roaming\Spotify\Spotify.exe"])
                except Exception:
                    webbrowser.open("https://open.spotify.com")
            else:
                webbrowser.open("https://open.spotify.com")
            return "✅ Opened Spotify."

        # Notepad / editor
        if "notepad" in name or "editor" in name or "text" in name:
            if system == "Windows":
                subprocess.Popen(["notepad"])
            else:
                try:
                    subprocess.Popen(["gedit"])
                except Exception:
                    subprocess.Popen(["nano"])
            return "✅ Opened editor."

        # VS Code
        if "code" in name or "vscode" in name or "visual studio" in name:
            try:
                subprocess.Popen(["code"])
                return "✅ Opened VS Code."
            except Exception:
                webbrowser.open("https://code.visualstudio.com")
                return "✅ Opened VS Code website."

        # Calculator
        if "calculator" in name or "calc" in name:
            if system == "Windows":
                subprocess.Popen(["calc"])
            else:
                try:
                    subprocess.Popen(["gnome-calculator"])
                except Exception:
                    subprocess.Popen(["xcalc"])
            return "✅ Opened calculator."

        # File explorer
        if "explorer" in name or "files" in name or "folder" in name:
            if system == "Windows":
                subprocess.Popen(["explorer"])
            elif system == "Darwin":
                subprocess.Popen(["open", "."])
            else:
                subprocess.Popen(["nautilus"])
            return "✅ Opened file explorer."

        # Try to run the name as a command
        try:
            if system == "Windows":
                subprocess.Popen(shlex.split(app_name), shell=True)
            else:
                subprocess.Popen(shlex.split(app_name))
            return f"✅ Attempting to launch {app_name}."
        except Exception:
            # fallback to web search
            webbrowser.open(f"https://www.google.com/search?q={app_name}")
            return f"🔍 Searched the web for {app_name}."
    except Exception as e:
        return f"❌ Failed to open {app_name}: {e}"

def play_song_web(query: str) -> str:
    """Open a YouTube search for the query as a universal fallback."""
    q = query.replace(" ", "+")
    webbrowser.open(f"https://www.youtube.com/results?search_query={q}")
    return f"🎵 Searching YouTube for {query}."

def system_command(cmd: str) -> str:
    """Run an arbitrary shell command (use cautiously)."""
    try:
        subprocess.Popen(cmd, shell=True)
        return f"⚙️ Executed: {cmd}"
    except Exception as e:
        return f"❌ Failed to run command: {e}"

# Main command processor - this is what the AI will call
def handle_desktop_command(user_input: str) -> str:
    """
    Main entry point for all desktop commands.
    This function analyzes the input and routes to appropriate handlers.
    """
    try:
        return process_smart_command(user_input)
    except Exception as e:
        return f"❌ Command processing error: {e}"
