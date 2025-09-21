# ai/tts.py
import pyttsx3
import threading

class TextToSpeech:
    def __init__(self, rate: int = 170):
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", rate)
        self._lock = threading.Lock()

        # Try to choose a voice that might approximate a Japanese accent in English
        voices = self.engine.getProperty("voices")
        for v in voices:
            name = getattr(v, "name", "").lower()
            vid = getattr(v, "id", "").lower()
            if "japanese" in name or "ja" in vid:
                self.engine.setProperty("voice", v.id)
                break
        # If none found, default voice will be used.

    def speak(self, text: str, block: bool = False):
        """
        Speak in background thread so GUI doesn't freeze.
        Set block=True if you want to wait until speech finishes.
        """
        def _run(txt):
            with self._lock:
                self.engine.say(txt)
                self.engine.runAndWait()

        t = threading.Thread(target=_run, args=(text,), daemon=True)
        t.start()
        if block:
            t.join()

    def speak_with_style(self, text: str, style_suffix: str = " desu~"):
        t = text.strip()
        if not t.endswith(style_suffix.strip()):
            t = t + style_suffix
        self.speak(t)
