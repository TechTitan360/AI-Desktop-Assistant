# ui/app_ui.py - Modern PySide6 UI with Effects
import sys
import threading
import time
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QTextEdit, 
                               QPushButton, QLabel, QHBoxLayout, QFrame, 
                               QScrollArea, QGraphicsDropShadowEffect, QSpacerItem, 
                               QSizePolicy, QStackedWidget, QGridLayout)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect
from PySide6.QtGui import QFont, QPalette, QColor, QLinearGradient, QBrush, QPainter, QPixmap
from ai.ai_client import LLM
from ai.voice import get_voice_assistant
import os
from dotenv import load_dotenv

# Load environment
load_dotenv()

class ModernButton(QPushButton):
    """Custom button with hover effects and gradients"""
    
    def __init__(self, text, color_scheme="blue"):
        super().__init__(text)
        self.color_scheme = color_scheme
        self.setMinimumHeight(45)
        self.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        
        # Color schemes
        schemes = {
            "blue": {"normal": "#4A90E2", "hover": "#5BA0F2", "pressed": "#3A80D2"},
            "green": {"normal": "#4CAF50", "hover": "#5CBF60", "pressed": "#3C9F40"},
            "purple": {"normal": "#9C27B0", "hover": "#AC37C0", "pressed": "#8C17A0"},
            "orange": {"normal": "#FF9800", "hover": "#FF9800", "pressed": "#E68600"},
            "red": {"normal": "#F44336", "hover": "#F55346", "pressed": "#E43326"}
        }
        
        colors = schemes.get(color_scheme, schemes["blue"])
        
        self.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {colors["normal"]}, stop:1 {colors["pressed"]});
                border: none;
                border-radius: 8px;
                color: white;
                padding: 8px 16px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {colors["hover"]}, stop:1 {colors["normal"]});
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {colors["pressed"]}, stop:1 {colors["pressed"]});
            }}
        """)
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(10)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)

class ChatMessage(QFrame):
    """Individual chat message with modern styling"""
    
    def __init__(self, text, is_user=True, message_type="normal"):
        super().__init__()
        self.setFrameShape(QFrame.Shape.NoFrame)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 5, 10, 5)
        
        # Message bubble
        bubble = QFrame()
        bubble.setMaximumWidth(400)
        
        if is_user:
            # User message (right side, blue)
            layout.addStretch()
            layout.addWidget(bubble)
            bubble.setStyleSheet("""
                QFrame {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 #4A90E2, stop:1 #5BA0F2);
                    border-radius: 15px;
                    padding: 10px;
                }
            """)
        else:
            # AI message (left side, gradient based on type)
            layout.addWidget(bubble)
            layout.addStretch()
            
            if message_type == "system":
                bg_color = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #9C27B0, stop:1 #AC37C0)"
            elif message_type == "error":
                bg_color = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #F44336, stop:1 #F55346)"
            else:
                bg_color = "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #2C3E50, stop:1 #3C4E60)"
            
            bubble.setStyleSheet(f"""
                QFrame {{
                    background: {bg_color};
                    border-radius: 15px;
                    padding: 10px;
                }}
            """)
        
        # Message text
        bubble_layout = QVBoxLayout()
        bubble_layout.setContentsMargins(10, 8, 10, 8)
        
        message_label = QLabel(text)
        message_label.setWordWrap(True)
        message_label.setFont(QFont("Segoe UI", 10))
        message_label.setStyleSheet("color: white; background: transparent;")
        
        bubble_layout.addWidget(message_label)
        bubble.setLayout(bubble_layout)
        
        # Add shadow to bubble
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(8)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 2)
        bubble.setGraphicsEffect(shadow)
        
        self.setLayout(layout)

class StatusIndicator(QLabel):
    """Animated status indicator"""
    
    def __init__(self):
        super().__init__()
        self.setFixedHeight(30)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #34495e, stop:1 #2c3e50);
                color: white;
                border-radius: 15px;
                padding: 5px 15px;
            }
        """)
        
        # Animation
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(300)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self.set_status("Ready ✨", "ready")
    
    def set_status(self, text, status_type="ready"):
        """Set status with color coding"""
        colors = {
            "ready": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #27ae60, stop:1 #2ecc71)",
            "listening": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #3498db, stop:1 #2980b9)",
            "thinking": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #f39c12, stop:1 #e67e22)",
            "speaking": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #9b59b6, stop:1 #8e44ad)",
            "error": "qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #e74c3c, stop:1 #c0392b)"
        }
        
        color = colors.get(status_type, colors["ready"])
        self.setStyleSheet(f"""
            QLabel {{
                background: {color};
                color: white;
                border-radius: 15px;
                padding: 5px 15px;
            }}
        """)
        self.setText(text)

class AnimeAssistantApp(QWidget):
    """Modern Anime AI Assistant with PySide6 and visual effects"""
    
    def __init__(self):
        super().__init__()
        self.init_ai()
        self.init_ui()
        self.setup_connections()
        self.apply_theme()
        
    def init_ai(self):
        """Initialize AI components"""
        self.ai_client = self.initialize_ai()
        self.voice_assistant = get_voice_assistant()
        
        # Desktop integration
        try:
            from system.desktop_integration import process_desktop_command
            self.process_desktop_command = process_desktop_command
        except ImportError:
            self.process_desktop_command = None
    
    def initialize_ai(self):
        """Initialize the AI client"""
        api_key = os.getenv("NVIDIA_API_KEY")
        model_name = os.getenv("MODEL_NAME", "nvidia/llama-3.1-nemotron-ultra-253b-v1")
        
        if not api_key:
            return None
        try:
            return LLM(api_key=api_key, model=model_name)
        except Exception as e:
            print(f"Failed to initialize AI client: {e}")
            return None
    
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("🎭 Anime AI Desktop Assistant")
        self.setGeometry(100, 100, 800, 700)
        self.setMinimumSize(600, 500)
        
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        self.create_header(main_layout)
        
        # Status indicator
        self.status_indicator = StatusIndicator()
        main_layout.addWidget(self.status_indicator)
        
        # Chat area
        self.create_chat_area(main_layout)
        
        # Input area
        self.create_input_area(main_layout)
        
        # Control buttons
        self.create_control_buttons(main_layout)
        
        self.setLayout(main_layout)
    
    def create_header(self, layout):
        """Create the header section"""
        header = QFrame()
        header.setFixedHeight(80)
        header.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #667eea, stop:1 #764ba2);
                border-radius: 15px;
            }
        """)
        
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(20, 0, 20, 0)
        
        # Title
        title = QLabel("🎭 Anime AI Desktop Assistant")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        
        # Live2D status
        self.live2d_status = QLabel("🎨 Live2D: Checking...")
        self.live2d_status.setFont(QFont("Segoe UI", 10))
        self.live2d_status.setStyleSheet("color: #ecf0f1; background: transparent;")
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.live2d_status)
        
        header.setLayout(header_layout)
        
        # Add shadow to header
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 3)
        header.setGraphicsEffect(shadow)
        
        layout.addWidget(header)
    
    def create_chat_area(self, layout):
        """Create the chat display area"""
        # Chat container
        chat_container = QFrame()
        chat_container.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
                border-radius: 15px;
                border: 1px solid #dee2e6;
            }
        """)
        
        chat_layout = QVBoxLayout()
        chat_layout.setContentsMargins(10, 10, 10, 10)
        
        # Scroll area for messages
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: #bdc3c7;
                width: 8px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #95a5a6;
                border-radius: 4px;
            }
        """)
        
        # Messages widget
        self.messages_widget = QWidget()
        self.messages_layout = QVBoxLayout()
        self.messages_layout.setSpacing(10)
        self.messages_layout.setContentsMargins(5, 5, 5, 5)
        self.messages_layout.addStretch()  # Push messages to bottom
        self.messages_widget.setLayout(self.messages_layout)
        
        self.scroll_area.setWidget(self.messages_widget)
        chat_layout.addWidget(self.scroll_area)
        
        chat_container.setLayout(chat_layout)
        layout.addWidget(chat_container)
    
    def create_input_area(self, layout):
        """Create the input area"""
        input_frame = QFrame()
        input_frame.setFixedHeight(120)
        input_frame.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 15px;
                border: 2px solid #e9ecef;
            }
        """)
        
        input_layout = QVBoxLayout()
        input_layout.setContentsMargins(15, 10, 15, 10)
        
        # Input text area
        self.input_text = QTextEdit()
        self.input_text.setMaximumHeight(60)
        self.input_text.setPlaceholderText("💬 Type your message or use voice input...")
        self.input_text.setFont(QFont("Segoe UI", 11))
        self.input_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 8px;
                background: #f8f9fa;
            }
            QTextEdit:focus {
                border: 2px solid #4A90E2;
                background: white;
            }
        """)
        
        input_layout.addWidget(self.input_text)
        input_frame.setLayout(input_layout)
        layout.addWidget(input_frame)
    
    def create_control_buttons(self, layout):
        """Create control buttons"""
        buttons_frame = QFrame()
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)
        
        # Voice button
        self.voice_btn = ModernButton("🎤 Voice Input", "blue")
        self.voice_btn.clicked.connect(self.handle_voice_input)
        
        # Send button
        self.send_btn = ModernButton("📤 Send", "green")
        self.send_btn.clicked.connect(self.handle_send)
        
        # Desktop commands button
        self.desktop_btn = ModernButton("🖥️ Desktop", "purple")
        self.desktop_btn.clicked.connect(self.show_desktop_help)
        
        # Settings button
        self.settings_btn = ModernButton("⚙️ Settings", "orange")
        self.settings_btn.clicked.connect(self.show_settings)
        
        buttons_layout.addWidget(self.voice_btn)
        buttons_layout.addWidget(self.send_btn)
        buttons_layout.addWidget(self.desktop_btn)
        buttons_layout.addWidget(self.settings_btn)
        
        buttons_frame.setLayout(buttons_layout)
        layout.addWidget(buttons_frame)
    
    def setup_connections(self):
        """Setup signal connections and timers"""
        # Timer for Live2D status updates
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_live2d_status)
        self.status_timer.start(3000)  # Update every 3 seconds
        
        # Enter key binding
        self.input_text.installEventFilter(self)
    
    def apply_theme(self):
        """Apply modern dark theme"""
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #2c3e50, stop:1 #3498db);
                color: #2c3e50;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)
    
    def add_message(self, text, is_user=True, message_type="normal"):
        """Add a message to the chat"""
        message = ChatMessage(text, is_user, message_type)
        
        # Insert before the stretch item
        self.messages_layout.insertWidget(self.messages_layout.count() - 1, message)
        
        # Scroll to bottom
        QTimer.singleShot(100, self.scroll_to_bottom)
    
    def scroll_to_bottom(self):
        """Scroll chat to bottom"""
        scrollbar = self.scroll_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def handle_send(self):
        """Handle send button click"""
        text = self.input_text.toPlainText().strip()
        if not text:
            return
        
        self.add_message(text, is_user=True)
        self.input_text.clear()
        
        # Disable controls during processing
        self.set_controls_enabled(False)
        self.status_indicator.set_status("🤖 AI is thinking...", "thinking")
        
        # Process in background
        threading.Thread(target=self.process_message, args=(text,), daemon=True).start()
    
    def handle_voice_input(self):
        """Handle voice input"""
        self.voice_btn.setText("🎤 Listening...")
        self.voice_btn.setEnabled(False)
        self.status_indicator.set_status("🎤 Listening for voice...", "listening")
        
        threading.Thread(target=self.process_voice, daemon=True).start()
    
    def process_voice(self):
        """Process voice input in background"""
        try:
            voice_text = self.voice_assistant.listen_for_voice_command(timeout=8)
            
            if voice_text:
                self.input_text.setPlainText(voice_text)
                self.add_message(f"🎤 {voice_text}", is_user=True)
                self.process_message(voice_text)
            else:
                self.status_indicator.set_status("🎤 No voice detected", "error")
                
        except Exception as e:
            self.add_message(f"🎤 Voice error: {e}", is_user=False, message_type="error")
        finally:
            self.voice_btn.setText("🎤 Voice Input")
            self.voice_btn.setEnabled(True)
            if not hasattr(self, '_processing'):
                self.status_indicator.set_status("Ready ✨", "ready")
    
    def process_message(self, text):
        """Process user message"""
        try:
            self._processing = True
            
            # Check for desktop commands first
            if self.process_desktop_command and self.is_desktop_command(text):
                self.status_indicator.set_status("🖥️ Processing desktop command...", "thinking")
                result = self.process_desktop_command(text)
                self.add_message(result, is_user=False, message_type="system")
                
                # Speak result
                if "✅" in result:
                    speech = f"Task completed! {result.replace('✅', '').strip()}"
                else:
                    speech = result.replace('❌', '').replace('⚠️', '').strip()
                
                self.status_indicator.set_status("🎭 Speaking...", "speaking")
                self.voice_assistant.speak_with_emotion(speech, "happy", block=False)
                
            else:
                # Regular AI conversation
                if not self.ai_client:
                    self.add_message("⚠️ AI client not initialized. Please set your NVIDIA_API_KEY.", 
                                   is_user=False, message_type="error")
                    return
                
                response = self.ai_client.chat(text)
                self.add_message(response, is_user=False)
                
                # Speak response with emotion
                self.status_indicator.set_status("🎭 Speaking...", "speaking")
                self.voice_assistant.respond_with_ai_emotion(text, response, block=False)
            
        except Exception as e:
            self.add_message(f"❌ Error: {e}", is_user=False, message_type="error")
        finally:
            del self._processing
            self.set_controls_enabled(True)
            QTimer.singleShot(2000, lambda: self.status_indicator.set_status("Ready ✨", "ready"))
    
    def is_desktop_command(self, text):
        """Check if text is a desktop command"""
        keywords = ["create", "delete", "screenshot", "open", "list", "search", 
                   "system", "cpu", "memory", "help", "window", "file"]
        return any(keyword in text.lower() for keyword in keywords)
    
    def set_controls_enabled(self, enabled):
        """Enable/disable controls"""
        self.send_btn.setEnabled(enabled)
        self.voice_btn.setEnabled(enabled)
        self.input_text.setEnabled(enabled)
    
    def update_live2d_status(self):
        """Update Live2D connection status"""
        try:
            if (hasattr(self.voice_assistant, 'live2d') and 
                self.voice_assistant.live2d and 
                self.voice_assistant.live2d.connector and 
                self.voice_assistant.live2d.connector.connected):
                self.live2d_status.setText("🎨 Live2D: Connected ✅")
            else:
                self.live2d_status.setText("🎨 Live2D: Offline ⚠️")
        except:
            self.live2d_status.setText("🎨 Live2D: Error ❌")
    
    def show_desktop_help(self):
        """Show desktop commands help"""
        if self.process_desktop_command:
            help_text = self.process_desktop_command("help")
            self.add_message(help_text, is_user=False, message_type="system")
        else:
            self.add_message("Desktop functionality not available. Install dependencies: pip install -r requirements.txt", 
                           is_user=False, message_type="error")
    
    def show_settings(self):
        """Show settings dialog"""
        self.add_message("⚙️ Settings panel coming soon! Voice settings available in main window.", 
                        is_user=False, message_type="system")
    
    def eventFilter(self, obj, event):
        """Handle keyboard events"""
        if obj == self.input_text and event.type() == event.Type.KeyPress:
            if event.key() == Qt.Key.Key_Return and not event.modifiers():
                self.handle_send()
                return True
        return super().eventFilter(obj, event)

def run_app():
    """Run the PySide6 application"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern style
    
    # Set application properties
    app.setApplicationName("Anime AI Desktop Assistant")
    app.setApplicationVersion("2.0")
    app.setOrganizationName("AI Assistant")
    
    window = AnimeAssistantApp()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    run_app()
