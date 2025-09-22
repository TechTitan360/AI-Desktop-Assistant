"""
Window Management System for Anime AI Assistant

Provides window control, screenshots, and desktop management functionality.
"""

import subprocess
import pyautogui
import time
from typing import List, Dict, Optional, Tuple
import psutil
import platform
from pathlib import Path
import json

# Configure pyautogui safety
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

class WindowManager:
    """Advanced window and desktop management"""
    
    def __init__(self):
        self.system = platform.system().lower()
        self.screenshot_dir = Path.home() / "Pictures" / "AI_Assistant_Screenshots"
        self.screenshot_dir.mkdir(exist_ok=True)
    
    def take_screenshot(self, region: Tuple[int, int, int, int] = None, filename: str = None) -> str:
        """Take a screenshot of the screen or specific region"""
        try:
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            
            if filename:
                filepath = self.screenshot_dir / f"{filename}_{timestamp}.png"
            else:
                filepath = self.screenshot_dir / f"screenshot_{timestamp}.png"
            
            if region:
                # Take screenshot of specific region (x, y, width, height)
                screenshot = pyautogui.screenshot(region=region)
            else:
                # Take full screenshot
                screenshot = pyautogui.screenshot()
            
            screenshot.save(str(filepath))
            return f"✅ Screenshot saved: {filepath}"
        
        except Exception as e:
            return f"❌ Screenshot failed: {e}"
    
    def get_screen_size(self) -> str:
        """Get screen resolution"""
        try:
            size = pyautogui.size()
            return f"📺 Screen size: {size.width}x{size.height}"
        except Exception as e:
            return f"❌ Failed to get screen size: {e}"
    
    def get_mouse_position(self) -> str:
        """Get current mouse position"""
        try:
            pos = pyautogui.position()
            return f"🖱️ Mouse position: ({pos.x}, {pos.y})"
        except Exception as e:
            return f"❌ Failed to get mouse position: {e}"
    
    def click_at(self, x: int, y: int, button: str = "left", clicks: int = 1) -> str:
        """Click at specific coordinates"""
        try:
            if button.lower() == "right":
                pyautogui.rightClick(x, y)
            elif button.lower() == "middle":
                pyautogui.middleClick(x, y)
            else:
                pyautogui.click(x, y, clicks=clicks)
            
            return f"✅ Clicked at ({x}, {y}) with {button} button"
        except Exception as e:
            return f"❌ Click failed: {e}"
    
    def scroll(self, clicks: int, x: int = None, y: int = None) -> str:
        """Scroll at current position or specific coordinates"""
        try:
            if x is not None and y is not None:
                pyautogui.scroll(clicks, x=x, y=y)
                return f"✅ Scrolled {clicks} clicks at ({x}, {y})"
            else:
                pyautogui.scroll(clicks)
                return f"✅ Scrolled {clicks} clicks at current position"
        except Exception as e:
            return f"❌ Scroll failed: {e}"
    
    def type_text(self, text: str, interval: float = 0.05) -> str:
        """Type text with specified interval between characters"""
        try:
            pyautogui.typewrite(text, interval=interval)
            return f"✅ Typed text: {text[:50]}{'...' if len(text) > 50 else ''}"
        except Exception as e:
            return f"❌ Typing failed: {e}"
    
    def press_key(self, key: str, presses: int = 1) -> str:
        """Press a specific key or key combination"""
        try:
            if "+" in key:
                # Handle key combinations like ctrl+c
                keys = [k.strip() for k in key.split("+")]
                pyautogui.hotkey(*keys)
                return f"✅ Pressed key combination: {key}"
            else:
                # Single key press
                for _ in range(presses):
                    pyautogui.press(key)
                return f"✅ Pressed {key} {presses} time(s)"
        except Exception as e:
            return f"❌ Key press failed: {e}"
    
    def find_on_screen(self, image_path: str, confidence: float = 0.8) -> str:
        """Find an image on screen and return its position"""
        try:
            if not Path(image_path).exists():
                return f"❌ Image file not found: {image_path}"
            
            location = pyautogui.locateOnScreen(image_path, confidence=confidence)
            
            if location:
                center = pyautogui.center(location)
                return f"✅ Found image at: ({center.x}, {center.y})"
            else:
                return f"❌ Image not found on screen: {image_path}"
        except Exception as e:
            return f"❌ Image search failed: {e}"
    
    def get_active_windows(self) -> str:
        """Get list of active windows"""
        try:
            if self.system == "windows":
                return self._get_windows_active_windows()
            elif self.system == "darwin":  # macOS
                return self._get_macos_active_windows()
            else:  # Linux
                return self._get_linux_active_windows()
        except Exception as e:
            return f"❌ Failed to get active windows: {e}"
    
    def _get_windows_active_windows(self) -> str:
        """Get active windows on Windows"""
        try:
            import win32gui
            import win32process
            
            def enum_windows_callback(hwnd, windows):
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    if title:
                        _, pid = win32process.GetWindowThreadProcessId(hwnd)
                        try:
                            process = psutil.Process(pid)
                            windows.append({
                                'title': title,
                                'process': process.name(),
                                'pid': pid,
                                'hwnd': hwnd
                            })
                        except:
                            pass
            
            windows = []
            win32gui.EnumWindows(enum_windows_callback, windows)
            
            if not windows:
                return "❌ No active windows found"
            
            result = "🪟 Active Windows:\\n"
            for i, window in enumerate(windows[:15], 1):  # Limit to 15 windows
                result += f"  {i}. {window['title']} ({window['process']})\\n"
            
            return result
        except ImportError:
            return "❌ Windows API not available (install pywin32)"
        except Exception as e:
            return f"❌ Windows enumeration failed: {e}"
    
    def _get_macos_active_windows(self) -> str:
        """Get active windows on macOS"""
        try:
            # Use AppleScript to get window list
            script = '''
            tell application "System Events"
                set windowList to {}
                repeat with proc in (every process whose background only is false)
                    repeat with win in (every window of proc)
                        set end of windowList to (name of win & " (" & name of proc & ")")
                    end repeat
                end repeat
                return windowList
            end tell
            '''
            
            result_raw = subprocess.run(['osascript', '-e', script], 
                                      capture_output=True, text=True)
            
            if result_raw.returncode == 0:
                windows = result_raw.stdout.strip().split(', ')
                result = "🪟 Active Windows:\\n"
                for i, window in enumerate(windows[:15], 1):
                    result += f"  {i}. {window}\\n"
                return result
            else:
                return "❌ Failed to get macOS windows"
        except Exception as e:
            return f"❌ macOS window enumeration failed: {e}"
    
    def _get_linux_active_windows(self) -> str:
        """Get active windows on Linux"""
        try:
            # Try using wmctrl first
            result = subprocess.run(['wmctrl', '-l'], capture_output=True, text=True)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\\n')
                result_text = "🪟 Active Windows:\\n"
                for i, line in enumerate(lines[:15], 1):
                    parts = line.split(None, 3)
                    if len(parts) >= 4:
                        title = parts[3]
                        result_text += f"  {i}. {title}\\n"
                return result_text
            else:
                return "❌ wmctrl not available (install with: sudo apt install wmctrl)"
        except FileNotFoundError:
            return "❌ wmctrl not found (install with: sudo apt install wmctrl)"
        except Exception as e:
            return f"❌ Linux window enumeration failed: {e}"
    
    def switch_window(self, window_identifier: str) -> str:
        """Switch to a specific window by title or process name"""
        try:
            if self.system == "windows":
                return self._switch_windows_window(window_identifier)
            elif self.system == "darwin":
                return self._switch_macos_window(window_identifier)
            else:
                return self._switch_linux_window(window_identifier)
        except Exception as e:
            return f"❌ Window switching failed: {e}"
    
    def _switch_windows_window(self, identifier: str) -> str:
        """Switch window on Windows"""
        try:
            import win32gui
            import win32con
            
            def find_window_callback(hwnd, param):
                title = win32gui.GetWindowText(hwnd)
                if identifier.lower() in title.lower():
                    param.append(hwnd)
            
            windows = []
            win32gui.EnumWindows(find_window_callback, windows)
            
            if windows:
                hwnd = windows[0]
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(hwnd)
                return f"✅ Switched to window: {win32gui.GetWindowText(hwnd)}"
            else:
                return f"❌ Window not found: {identifier}"
        except ImportError:
            return "❌ Windows API not available"
        except Exception as e:
            return f"❌ Windows switch failed: {e}"
    
    def _switch_macos_window(self, identifier: str) -> str:
        """Switch window on macOS"""
        try:
            script = f'''
            tell application "System Events"
                repeat with proc in (every process whose background only is false)
                    if name of proc contains "{identifier}" then
                        set frontmost of proc to true
                        return "Switched to " & name of proc
                    end if
                end repeat
                return "Window not found"
            end tell
            '''
            
            result = subprocess.run(['osascript', '-e', script], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                return f"✅ {result.stdout.strip()}"
            else:
                return f"❌ Window not found: {identifier}"
        except Exception as e:
            return f"❌ macOS switch failed: {e}"
    
    def _switch_linux_window(self, identifier: str) -> str:
        """Switch window on Linux"""
        try:
            # Get window list
            result = subprocess.run(['wmctrl', '-l'], capture_output=True, text=True)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\\n')
                for line in lines:
                    if identifier.lower() in line.lower():
                        window_id = line.split()[0]
                        subprocess.run(['wmctrl', '-i', '-a', window_id])
                        return f"✅ Switched to window: {line.split(None, 3)[3]}"
                
                return f"❌ Window not found: {identifier}"
            else:
                return "❌ wmctrl not available"
        except Exception as e:
            return f"❌ Linux switch failed: {e}"
    
    def minimize_all_windows(self) -> str:
        """Minimize all windows (show desktop)"""
        try:
            if self.system == "windows":
                pyautogui.hotkey('win', 'd')
            elif self.system == "darwin":
                pyautogui.hotkey('f11')  # Mission Control
            else:
                pyautogui.hotkey('ctrl', 'alt', 'd')
            
            return "✅ Minimized all windows"
        except Exception as e:
            return f"❌ Failed to minimize windows: {e}"
    
    def lock_screen(self) -> str:
        """Lock the screen"""
        try:
            if self.system == "windows":
                pyautogui.hotkey('win', 'l')
            elif self.system == "darwin":
                pyautogui.hotkey('ctrl', 'shift', 'power')
            else:
                pyautogui.hotkey('ctrl', 'alt', 'l')
            
            return "✅ Screen locked"
        except Exception as e:
            return f"❌ Failed to lock screen: {e}"

# Global window manager instance
window_manager = WindowManager()

def handle_window_command(command: str, *args) -> str:
    """Handle window-related commands"""
    command = command.lower().strip()
    
    if "screenshot" in command or "capture" in command:
        filename = args[0] if len(args) > 0 else None
        if "region" in command and len(args) >= 4:
            # Region screenshot: x, y, width, height
            region = (int(args[0]), int(args[1]), int(args[2]), int(args[3]))
            filename = args[4] if len(args) > 4 else None
            return window_manager.take_screenshot(region, filename)
        else:
            return window_manager.take_screenshot(filename=filename)
    
    elif "screen size" in command or "resolution" in command:
        return window_manager.get_screen_size()
    
    elif "mouse position" in command:
        return window_manager.get_mouse_position()
    
    elif "click" in command:
        if len(args) >= 2:
            x, y = int(args[0]), int(args[1])
            button = args[2] if len(args) > 2 else "left"
            clicks = int(args[3]) if len(args) > 3 else 1
            return window_manager.click_at(x, y, button, clicks)
        return "❌ Please specify x and y coordinates"
    
    elif "scroll" in command:
        if len(args) >= 1:
            clicks = int(args[0])
            x = int(args[1]) if len(args) > 1 else None
            y = int(args[2]) if len(args) > 2 else None
            return window_manager.scroll(clicks, x, y)
        return "❌ Please specify scroll amount"
    
    elif "type" in command:
        if len(args) >= 1:
            text = " ".join(args)
            return window_manager.type_text(text)
        return "❌ Please specify text to type"
    
    elif "press" in command or "key" in command:
        if len(args) >= 1:
            key = args[0]
            presses = int(args[1]) if len(args) > 1 else 1
            return window_manager.press_key(key, presses)
        return "❌ Please specify key to press"
    
    elif "find image" in command:
        if len(args) >= 1:
            confidence = float(args[1]) if len(args) > 1 else 0.8
            return window_manager.find_on_screen(args[0], confidence)
        return "❌ Please specify image path"
    
    elif "list windows" in command or "active windows" in command:
        return window_manager.get_active_windows()
    
    elif "switch window" in command or "switch to" in command:
        if len(args) >= 1:
            return window_manager.switch_window(args[0])
        return "❌ Please specify window name or process"
    
    elif "minimize all" in command or "show desktop" in command:
        return window_manager.minimize_all_windows()
    
    elif "lock screen" in command:
        return window_manager.lock_screen()
    
    else:
        return f"❌ Unknown window command: {command}"