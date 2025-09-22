# ai/tts.py
import edge_tts
import asyncio
import pygame
import io
import threading
import tempfile
import os

class TextToSpeech:
    def __init__(self, voice: str = "ja-JP-NanamiNeural", rate: str = "+10%", pitch: str = "+5Hz"):
        """
        Initialize EdgeTTS with Japanese voices for anime-style speech.
        
        Available Japanese voices:
        - ja-JP-NanamiNeural (Female, natural)
        - ja-JP-KeitaNeural (Male, natural)
        - ja-JP-AoiNeural (Female, cheerful)
        - ja-JP-DaichiNeural (Male, cheerful)
        - ja-JP-MayuNeural (Female, calm)
        - ja-JP-NaokiNeural (Male, calm)
        - ja-JP-ShioriNeural (Female, young)
        """
        self.voice = voice
        self.rate = rate
        self.pitch = pitch
        self._lock = threading.Lock()
        
        # Initialize pygame mixer for audio playback
        try:
            pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=1024)
            pygame.mixer.init()
            self.mixer_initialized = True
        except pygame.error as e:
            print(f"Warning: Could not initialize pygame mixer: {e}")
            self.mixer_initialized = False

    def _preprocess_text_for_speech(self, text: str) -> str:
        """
        Preprocess text to make it sound natural when spoken.
        Converts expressions, actions, and anime terms to pronounceable text.
        """
        import re
        
        # Remove or convert common action expressions
        action_replacements = {
            r'\*giggles?\*': 'hehe',
            r'\*laughs?\*': 'ahaha',
            r'\*chuckles?\*': 'hehe',
            r'\*sighs?\*': 'ahh',
            r'\*gasps?\*': 'ah!',
            r'\*squeals?\*': 'kyaa!',
            r'\*screams?\*': 'kyaa!',
            r'\*yawns?\*': '',  # Remove, don't pronounce
            r'\*sniffles?\*': '',  # Remove
            r'\*blushes?\*': '',
            r'\*smiles?\*': '',
            r'\*grins?\*': '',
            r'\*winks?\*': '',
            r'\*nods?\*': '',
            r'\*shrugs?\*': '',
            r'\*tilts head\*': '',
            r'\*looks away\*': '',
            r'\*scratches head\*': '',
            r'\*waves\*': '',
            r'\*claps\*': 'yay!',
            r'\*cheers?\*': 'hooray!',
            r'\*celebrates?\*': 'yay!',
            r'\*dances?\*': '',  # Remove, too dramatic
            r'\*cries?\*': '',   # Remove, let emotion show through voice
            r'\*sobs?\*': '',    # Remove
            r'\*whimpers?\*': '', # Remove
            r'\*whispers?\*': '',
            r'\*shouts?\*': '',
            r'\*mumbles?\*': '',
            # Remove emotional expressions that shouldn't be spoken
            r'\*happy\*': '',
            r'\*sad\*': '',
            r'\*excited\*': '',
            r'\*nervous\*': '',
            r'\*embarrassed\*': '',
            r'\*confused\*': '',
            r'\*surprised\*': '',
            r'\*angry\*': '',
            r'\*disappointed\*': '',
        }
        
        # Convert anime expressions to natural pronunciation (less dramatic)
        anime_expressions = {
            r'\buhh+\b': 'uh',
            r'\behh+\b': 'eh',
            r'\bahh+\b': 'ah',
            r'\bohh+\b': 'oh',
            r'\bhmm+\b': 'hmm',
            r'\bumm+\b': 'um',
            r'\berr+\b': 'er',
            r'\bkyaa+\b': 'kyah',     # Less dramatic
            r'\bnyaa+\b': 'nya',      # Simplified
            r'\buwaa+\b': 'uwah',     # Less dramatic
            r'\baww+\b': 'aww',
            r'\boww+\b': 'ow',
            r'\bwow+\b': 'wow',
            r'\byay+\b': 'yay',
            r'\bhehe+\b': 'hehe',
            r'\bahaha+\b': 'haha',    # Less repetitive
            r'\bfufu+\b': 'fufu',
            r'\bdesu\b': 'desu',
            r'\bne\b': 'neh',
            r'\bsugoi\b': 'sugoi',
            r'\bkawaii\b': 'kawaii',
            r'\barigato\b': 'arigato',
            r'\bgomenasai\b': 'gomenasai',
            r'\bsenpai\b': 'senpai',
            r'\bkun\b': 'kun',
            r'\bchan\b': 'chan',
            r'\bsama\b': 'sama',
        }
        
        # Letter repetitions that should be pronounced as extended sounds
        letter_extensions = {
            r'\bnooo+\b': 'nooo',
            r'\byeaa+h\b': 'yeah',
            r'\bokaa+y\b': 'okay',
            r'\bsoo+\b': 'so',
            r'\btooo+\b': 'too',
        }
        
        processed_text = text
        
        # Apply action replacements
        for pattern, replacement in action_replacements.items():
            processed_text = re.sub(pattern, replacement, processed_text, flags=re.IGNORECASE)
        
        # Apply anime expression fixes
        for pattern, replacement in anime_expressions.items():
            processed_text = re.sub(pattern, replacement, processed_text, flags=re.IGNORECASE)
        
        # Apply letter extension fixes
        for pattern, replacement in letter_extensions.items():
            processed_text = re.sub(pattern, replacement, processed_text, flags=re.IGNORECASE)
        
        # Clean up multiple spaces and punctuation
        processed_text = re.sub(r'\s+', ' ', processed_text)  # Multiple spaces to single
        processed_text = re.sub(r'\s*\*[^*]*\*\s*', ' ', processed_text)  # Remove remaining *actions*
        
        # Reduce over-pronunciation by normalizing excessive punctuation
        processed_text = re.sub(r'!{2,}', '!', processed_text)  # Multiple ! to single
        processed_text = re.sub(r'\?{2,}', '?', processed_text)  # Multiple ? to single
        processed_text = re.sub(r'\.{3,}', '...', processed_text)  # Multiple . to ellipsis
        
        # Remove emotion words that might be spelled out
        emotion_words = [
            r'\bhappy\b', r'\bsad\b', r'\bexcited\b', r'\bnervous\b',
            r'\bembarrassed\b', r'\bconfused\b', r'\bsurprised\b',
            r'\bangry\b', r'\bdisappointed\b', r'\bworried\b',
            r'\bannoyed\b', r'\bfrustrated\b', r'\brelieved\b'
        ]
        
        for emotion_pattern in emotion_words:
            # Only remove if it's at the end of sentence or followed by punctuation
            processed_text = re.sub(emotion_pattern + r'(?=\s*[.!?]|$)', '', processed_text, flags=re.IGNORECASE)
        
        # Reduce dramatic capitalizations
        processed_text = re.sub(r'\b[A-Z]{3,}\b', lambda m: m.group().capitalize(), processed_text)
        
        processed_text = processed_text.strip()
        
        # Ensure the text ends with proper punctuation for natural speech rhythm
        if processed_text and not processed_text[-1] in '.!?':
            processed_text += '.'
        
        return processed_text

    async def _generate_speech_async(self, text: str) -> bytes:
        """Generate speech audio data using EdgeTTS with preprocessed text"""
        # Preprocess text for better speech
        speech_text = self._preprocess_text_for_speech(text)
        
        communicate = edge_tts.Communicate(speech_text, self.voice, rate=self.rate, pitch=self.pitch)
        audio_data = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data += chunk["data"]
        return audio_data

    def speak(self, text: str, block: bool = False, callback=None):
        """
        Speak text using EdgeTTS with Japanese voice.
        
        Args:
            text: Text to speak
            block: Whether to wait for speech to finish
            callback: Function to call when speech starts/ends (for Live2D sync)
        """
        def _run():
            try:
                with self._lock:
                    # Generate speech
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    audio_data = loop.run_until_complete(self._generate_speech_async(text))
                    loop.close()
                    
                    if not audio_data:
                        print("No audio data generated")
                        return
                    
                    # Create temporary file for audio
                    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_file:
                        temp_file.write(audio_data)
                        temp_path = temp_file.name
                    
                    try:
                        # Callback for animation start
                        if callback:
                            callback("start", len(text))
                        
                        # Ensure mixer is initialized
                        if not self.mixer_initialized:
                            try:
                                pygame.mixer.init()
                                self.mixer_initialized = True
                            except pygame.error:
                                print("Failed to initialize audio mixer")
                                if callback:
                                    callback("error", 0)
                                return
                        
                        # Play audio using pygame
                        pygame.mixer.music.load(temp_path)
                        pygame.mixer.music.play()
                        
                        # Wait for playback to finish
                        while pygame.mixer.music.get_busy():
                            pygame.time.wait(100)
                        
                        # Callback for animation end
                        if callback:
                            callback("end", 0)
                            
                    finally:
                        # Clean up temporary file
                        try:
                            os.unlink(temp_path)
                        except:
                            pass
                            
            except Exception as e:
                print(f"TTS Error: {e}")
                if callback:
                    callback("error", 0)

        thread = threading.Thread(target=_run, daemon=True)
        thread.start()
        
        if block:
            thread.join()
        
        return thread

    def speak_with_style(self, text: str, style_suffix: str = "!", block: bool = False, callback=None):
        """
        Speak English text with Japanese accent and anime-style suffix.
        
        Args:
            text: Base English text to speak
            style_suffix: Anime-style suffix (default: "!")
            block: Whether to wait for speech to finish
            callback: Function for Live2D synchronization
        """
        # Add anime-style suffix if not present
        styled_text = text.strip()
        if not styled_text.endswith(('.', '!', '?', '...')):
            styled_text += style_suffix
        
        return self.speak(styled_text, block, callback)

    def set_voice(self, voice: str):
        """Change the voice model"""
        self.voice = voice

    def set_speaking_rate(self, rate: str):
        """Change speaking rate (e.g., '+20%', '-10%')"""
        self.rate = rate

    def set_pitch(self, pitch: str):
        """Change pitch (e.g., '+10%', '-5%')"""
        self.pitch = pitch

    @staticmethod
    def get_available_voices():
        """Get list of available Japanese voices"""
        return [
            "ja-JP-NanamiNeural",  # Female, natural
            "ja-JP-KeitaNeural",   # Male, natural  
            "ja-JP-AoiNeural",     # Female, cheerful
            "ja-JP-DaichiNeural",  # Male, cheerful
            "ja-JP-MayuNeural",    # Female, calm
            "ja-JP-NaokiNeural",   # Male, calm
            "ja-JP-ShioriNeural",  # Female, young
        ]

    def cleanup(self):
        """Clean up resources"""
        try:
            pygame.mixer.quit()
        except:
            pass
