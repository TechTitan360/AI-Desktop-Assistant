# 🤖 AI Desktop Assistant

A modern anime-themed desktop AI assistant powered by NVIDIA's LLaMA models, featuring voice interaction, Live2D character integration, and an elegant PySide6 interface with modern visual effects.

## ✨ Features

- **🧠 Advanced AI Chat**: Powered by NVIDIA's LLaMA-3.1 Nemotron Ultra model
- **🎤 Voice Recognition**: Real-time speech-to-text using Google Web Speech API
- **🔊 Text-to-Speech**: Natural voice synthesis with anime-style expressions
- **🎭 Live2D Integration**: Compatible with VTube Studio for animated character responses
- **💻 System Commands**: Voice-controlled app launching and system interaction
- **🎨 Modern PySide6 UI**: Professional interface with gradients, shadows, and smooth animations
- **✨ Visual Effects**: Chat bubbles, animated status indicators, and modern styling
- **🌐 Cross-Platform**: Works on Windows, macOS, and Linux

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- Microphone for voice input (optional)
- NVIDIA API key for LLM access
- VTube Studio (optional, for Live2D features)

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/TechTitan360/AI-Desktop-Assistant.git
   cd AI-Desktop-Assistant
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   **Note**: This application requires PySide6 for the modern UI. It will be installed automatically with the requirements.

3. **Configure environment variables**
   ```bash
   # Copy the example environment file
   cp .env.example .env
   ```
   
   Then edit `.env` and add your actual API key:
   ```bash
   # Required
   NVIDIA_API_KEY=your_actual_nvidia_api_key_here
   
   # Optional (defaults provided)
   MODEL_NAME=nvidia/llama-3.1-nemotron-ultra-253b-v1
   OLLAMA_MODEL=llama3
   VTS_WS_URL=ws://127.0.0.1:8001
   MAX_HISTORY=4
   ```
   
   **⚠️ Important**: Never commit your `.env` file to version control!

4. **Set up Live2D (Optional)**
   - Install VTube Studio
   - Enable the WebSocket plugin
   - Place your `.moc3` character file in `assets/models/`

## 🚀 Usage

### Modern PySide6 Interface

Run the main application:
```bash
python main.py
```

The elegant PySide6 GUI will open featuring:
- Modern chat interface with bubble messages and shadows
- Gradient backgrounds and smooth animations
- Animated status indicators and visual feedback
- Professional typography and color-coded messages
- Voice input button with visual state changes
- Real-time Live2D character integration area

### Voice Interaction

The assistant supports voice commands through the integrated speech recognition system:
- Automatic ambient noise adjustment
- Google Web Speech API for accurate recognition
- Anime-style text-to-speech responses

### System Commands

The AI can execute various system commands:
- **Open applications**: "Open Chrome", "Launch Spotify", "Start Notepad"
- **Play music**: "Play [song name]" (opens YouTube search)
- **System operations**: Basic shell command execution

### Live2D Character

When connected to VTube Studio:
- Character mouth movements sync with speech
- Real-time parameter control via WebSocket
- Compatible with standard Live2D models

## 🏗️ Project Structure

```
AI-Desktop-Assistant/
├── main.py                 # Main application entry point
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── ai/                    # AI and ML components
│   ├── ai_client.py       # NVIDIA LLM client
│   ├── stt.py            # Speech-to-text engine
│   ├── tts.py            # Text-to-speech engine
│   ├── nlp.py            # Natural language processing
│   └── voice.py          # Voice interaction handler
├── ui/                    # User interface components
│   ├── app_ui.py         # Main GUI application
│   └── live2d.py         # Live2D/VTube Studio integration
├── system/                # System interaction
│   └── commands.py       # System command handlers
├── actions/               # Action handlers
│   └── command_handler.py # Command processing logic
└── assets/               # Static assets
    ├── icons/            # UI icons
    ├── models/           # Live2D models
    └── sounds/           # Audio files
```

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NVIDIA_API_KEY` | Required | Your NVIDIA API key for LLM access |
| `OLLAMA_MODEL` | `llama3` | Local Ollama model name |
| `VTS_WS_URL` | `ws://127.0.0.1:8001` | VTube Studio WebSocket URL |
| `MAX_HISTORY` | `4` | Maximum conversation history length |

### Model Configuration

The assistant uses NVIDIA's LLaMA-3.1 Nemotron Ultra 253B model by default. You can modify the model in `ai/ai_client.py`:

```python
self.model = "nvidia/llama-3.1-nemotron-ultra-253b-v1"
```

### Voice Settings

Customize voice parameters in `ai/tts.py`:
- Speech rate
- Voice selection (attempts Japanese accent)
- Anime-style suffixes ("desu~")

## 🎮 Live2D Setup

1. **Install VTube Studio**
   - Download from [VTube Studio website](https://denchisoft.com/)
   - Install the WebSocket plugin

2. **Prepare Character Model**
   - Place your `.moc3` file in `assets/models/character.moc3`
   - Ensure your model has compatible parameters (e.g., `ParamMouthOpenY`)

3. **Configure WebSocket**
   - Start VTube Studio
   - Enable WebSocket plugin on port 8001
   - Load your character model

## 🔧 Development

### Adding New Commands

Extend system commands in `system/commands.py`:

```python
def your_custom_command(args: str) -> str:
    """Your custom command implementation"""
    # Implementation here
    return "Command executed successfully"
```

### Customizing AI Personality

Modify the system prompt in `ai/ai_client.py`:

```python
{"role": "system", "content": "You are a helpful anime assistant."}
```

### Adding Voice Languages

Extend TTS voice selection in `ai/tts.py` to support additional languages and accents.

## 🐛 Troubleshooting

### Common Issues

**Voice Recognition Not Working**
- Check microphone permissions
- Verify PyAudio installation: `pip install pyaudio`
- Test with `python -c "import speech_recognition"`

**Live2D Connection Failed**
- Ensure VTube Studio is running
- Check WebSocket plugin is enabled
- Verify port 8001 is not blocked

**NVIDIA API Errors**
- Verify your API key is valid
- Check your API quota/limits
- Ensure stable internet connection

### Debug Mode

Enable verbose logging by modifying the error handling in `ai/ai_client.py` to print full exception details.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Development Setup

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and test thoroughly
4. Commit your changes: `git commit -am 'Add feature'`
5. Push to the branch: `git push origin feature-name`
6. Submit a pull request

## 🙏 Acknowledgments

- **NVIDIA** for providing the LLaMA API
- **VTube Studio** for Live2D integration capabilities
- **OpenAI** for the API interface standard
- **Google** for the Web Speech API

## 📬 Support

If you encounter any issues or have questions:
- Open an issue on GitHub
- Check the troubleshooting section above
- Review the configuration documentation

---

**Made with ❤️ by TechTitan360**

*Experience the future of desktop AI assistants with anime charm!*