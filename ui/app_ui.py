# ui/app_ui.py
import sys
import threading
import time
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QTextEdit, QPushButton, QLabel, QHBoxLayout
from PyQt5.QtCore import Qt
from ai.stt import SpeechToText
from ai.tts import TextToSpeech
from ai.llm import OllamaLLM
from ai.nlp import parse_intent
from system.commands import open_app, play_song_web
from ui.live2d import connector

class AppWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Anime AI Desktop Assistant")
        self.setGeometry(200, 200, 560, 520)

        layout = QVBoxLayout()

        self.status = QLabel("Ready ✨")
        layout.addWidget(self.status)

        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)
        layout.addWidget(self.chat_area)

        self.input_box = QTextEdit()
        self.input_box.setFixedHeight(70)
        self.input_box.installEventFilter(self)
        layout.addWidget(self.input_box)

        btns = QHBoxLayout()
        self.send_btn = QPushButton("Send")
        self.send_btn.clicked.connect(self.on_send)
        btns.addWidget(self.send_btn)

        self.mic_btn = QPushButton("🎤 Speak")
        self.mic_btn.clicked.connect(self.on_mic)
        btns.addWidget(self.mic_btn)

        layout.addLayout(btns)
        self.setLayout(layout)

        # Core components
        self.llm = OllamaLLM()
        self.stt = SpeechToText()
        self.tts = TextToSpeech()
        # try connecting to Live2D in background
        threading.Thread(target=connector.connect, daemon=True).start()

    def eventFilter(self, obj, event):
        if obj == self.input_box and event.type() == event.KeyPress:
            if event.key() == Qt.Key_Return and not event.modifiers():
                self.on_send()
                return True
        return super().eventFilter(obj, event)

    def append_user(self, text: str):
        self.chat_area.append(f"👤 You: {text}")

    def append_bot(self, text: str):
        self.chat_area.append(f"🤖 AI: {text}\n")

    def append_system(self, text: str):
        self.chat_area.append(f"🔧 {text}")

    def on_send(self):
        text = self.input_box.toPlainText().strip()
        if not text:
            return
        self.append_user(text)
        self.input_box.clear()
        threading.Thread(target=self._handle_text, args=(text,), daemon=True).start()

    def on_mic(self):
        self.status.setText("Listening...")
        self.append_system("Listening...")
        threading.Thread(target=self._handle_voice, daemon=True).start()

    def _handle_voice(self):
        text = self.stt.listen()
        self.status.setText("Ready")
        if not text:
            self.append_system("Couldn't understand. Try again.")
            return
        self.append_user(text)
        self._handle_text(text)

    def _handle_text(self, text: str):
        # Local intent parse first — cheap, no LLM call
        intent, params = parse_intent(text)
        if intent == "play_song":
            q = params.get("query", "")
            self.append_system(f"Playing {q}...")
            res = play_song_web(q)
            self.append_system(res)
            self.tts.speak_with_style(f"Playing {q}")
            return

        if intent == "open_app":
            app = params.get("app", "")
            res = open_app(app)
            self.append_system(res)
            self.tts.speak_with_style(f"I opened {app}")
            return

        if intent == "search":
            q = params.get("query", "")
            self.append_system(f"Searching {q}...")
            import webbrowser
            webbrowser.open(f"https://www.google.com/search?q={q}")
            self.tts.speak_with_style(f"I searched for {q}")
            return

        if intent == "get_time":
            import datetime
            now = datetime.datetime.now().strftime("%I:%M %p")
            self.append_bot(f"The time is {now}")
            self.tts.speak_with_style(f"The time is {now}")
            return

        # fallback -> run local LLM
        self.append_system("Thinking...")
        reply = self.llm.chat(text)
        self.append_bot(reply)

        # Very basic mouth pulses for lip-sync
        if connector.connected:
            for v in [0.2, 0.6, 1.0, 0.4, 0.0]:
                connector.set_mouth(v)
                time.sleep(0.05)

        # Speak reply
        self.tts.speak_with_style(reply)

def run_app():
    app = QApplication(sys.argv)
    win = AppWindow()
    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    run_app()
