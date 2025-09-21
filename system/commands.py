# system/commands.py
import webbrowser
import subprocess
import platform
import shlex
from typing import Tuple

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
            return "Opened Chrome."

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
            return "Opened Spotify."

        # Notepad / editor
        if "notepad" in name or "editor" in name or "text" in name:
            if system == "Windows":
                subprocess.Popen(["notepad"])
            else:
                try:
                    subprocess.Popen(["gedit"])
                except Exception:
                    subprocess.Popen(["nano"])
            return "Opened editor."

        # Try to run the name as a command
        try:
            if system == "Windows":
                subprocess.Popen(shlex.split(app_name), shell=True)
            else:
                subprocess.Popen(shlex.split(app_name))
            return f"Attempting to launch {app_name}."
        except Exception:
            # fallback to web search
            webbrowser.open(f"https://www.google.com/search?q={app_name}")
            return f"Searched the web for {app_name}."
    except Exception as e:
        return f"Failed to open {app_name}: {e}"

def play_song_web(query: str) -> str:
    """Open a YouTube search for the query as a universal fallback."""
    q = query.replace(" ", "+")
    webbrowser.open(f"https://www.youtube.com/results?search_query={q}")
    return f"Searching YouTube for {query}."

def system_command(cmd: str) -> str:
    """Run an arbitrary shell command (use cautiously)."""
    try:
        subprocess.Popen(cmd, shell=True)
        return f"Executed: {cmd}"
    except Exception as e:
        return f"Failed to run command: {e}"
