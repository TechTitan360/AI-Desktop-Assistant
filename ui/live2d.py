# ui/live2d.py
"""
Enhanced VTube Studio / Live2D connector for character.moc3 integration.

Supports advanced parameter control for realistic anime character animations
synchronized with speech and expressions.
"""
import threading
import json
import time
import config
import math
import random

try:
    import websocket
    VTS_AVAILABLE = True
except Exception:
    VTS_AVAILABLE = False

class Live2DConnector:
    def __init__(self, ws_url: str = config.VTS_WS_URL):
        self.ws_url = ws_url
        self.ws = None
        self.connected = False
        self._lock = threading.Lock()
        self.is_speaking = False
        self.animation_thread = None
        self.last_send_time = 0
        self.min_send_interval = 0.1  # 100ms minimum between sends
        self.max_retries = 3
        
        # Animation parameters for more realistic expressions
        self.base_params = {
            "ParamMouthOpenY": 0.0,
            "ParamEyeLOpen": 1.0,
            "ParamEyeROpen": 1.0,
            "ParamEyeBallX": 0.0,
            "ParamEyeBallY": 0.0,
            "ParamBrowLY": 0.0,
            "ParamBrowRY": 0.0,
            "ParamBodyAngleX": 0.0,
            "ParamBodyAngleY": 0.0,
            "ParamBodyAngleZ": 0.0,
        }

    def connect(self, timeout=5):
        """Connect to VTube Studio with enhanced error handling"""
        if not VTS_AVAILABLE:
            print("VTube Studio websocket client not installed; Live2D will be disabled.")
            return False
            
        try:
            # Clean up any existing connection
            if self.ws:
                try:
                    self.ws.close()
                except:
                    pass
                    
            self.ws = websocket.create_connection(self.ws_url, timeout=timeout)
            self.connected = True
            print("✅ Connected to VTube Studio websocket.")
            
            # Initialize character to neutral state
            self._set_neutral_pose()
            return True
            
        except Exception as e:
            self.connected = False
            print(f"❌ VTube Studio connect failed: {e}")
            return False

    def is_connection_healthy(self):
        """Check if the WebSocket connection is still healthy"""
        if not self.connected or not self.ws:
            return False
            
        try:
            # Send a lightweight ping to test connection
            test_msg = {
                "apiName": "VTubeStudioPublicAPI",
                "apiVersion": "1.0",
                "requestID": "health_check",
                "messageType": "APIStateRequest"
            }
            
            self.ws.settimeout(1.0)
            self.ws.send(json.dumps(test_msg))
            response = self.ws.recv()
            return True
            
        except Exception:
            self.connected = False
            return False

    def _send_parameter(self, param_id: str, value: float):
        """Send a single parameter to VTube Studio"""
        if not self.connected:
            return False
            
        try:
            msg = {
                "apiName": "VTubeStudioPublicAPI",
                "apiVersion": "1.0",
                "requestID": f"setParam_{param_id}",
                "messageType": "InjectParameterData",
                "data": {
                    "parameterValues": [
                        {
                            "id": param_id,
                            "value": float(value)
                        }
                    ]
                }
            }
            
            with self._lock:
                self.ws.send(json.dumps(msg))
            return True
            
        except Exception as e:
            print(f"Live2D parameter send error ({param_id}): {e}")
            return False

    def _send_multiple_parameters(self, params: dict):
        """Send multiple parameters in a single message with rate limiting and retry logic"""
        if not self.connected:
            return False
            
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_send_time
        if time_since_last < self.min_send_interval:
            time.sleep(self.min_send_interval - time_since_last)
            
        for retry in range(self.max_retries):
            try:
                parameter_values = [
                    {"id": param_id, "value": float(value)}
                    for param_id, value in params.items()
                ]
                
                msg = {
                    "apiName": "VTubeStudioPublicAPI",
                    "apiVersion": "1.0",
                    "requestID": f"setMultipleParams_{int(time.time() * 1000)}",
                    "messageType": "InjectParameterData",
                    "data": {
                        "parameterValues": parameter_values
                    }
                }
                
                with self._lock:
                    if self.ws and self.connected:
                        self.ws.send(json.dumps(msg))
                        self.last_send_time = time.time()
                        return True
                return False
                
            except (ConnectionResetError, ConnectionAbortedError, OSError) as e:
                print(f"Live2D connection lost (attempt {retry + 1}/{self.max_retries}): {e}")
                self.connected = False
                
                # Try to reconnect if not the last retry
                if retry < self.max_retries - 1:
                    time.sleep(0.5 * (retry + 1))  # Progressive backoff
                    if self.connect():
                        continue
                return False
                
            except Exception as e:
                print(f"Live2D parameter error (attempt {retry + 1}/{self.max_retries}): {e}")
                if retry < self.max_retries - 1:
                    time.sleep(0.2)
                    continue
                return False
                
        return False

    def _set_neutral_pose(self):
        """Set character to neutral, idle pose"""
        neutral_params = {
            "ParamMouthOpenY": 0.0,
            "ParamEyeLOpen": 1.0,
            "ParamEyeROpen": 1.0,
            "ParamEyeBallX": 0.0,
            "ParamEyeBallY": 0.0,
            "ParamBrowLY": 0.0,
            "ParamBrowRY": 0.0,
        }
        self._send_multiple_parameters(neutral_params)

    def start_speaking_animation(self, text_length: int = 50):
        """Start mouth animation for speaking with optimized performance"""
        if not self.connected:
            return
            
        self.is_speaking = True
        
        def _animate_mouth():
            """Animate mouth movement while speaking with reduced network stress"""
            frames = 0
            base_intensity = min(0.8, text_length / 120.0)  # Reduced max intensity
            last_params = {}  # Track last sent parameters to avoid redundant sends
            
            while self.is_speaking and self.connected:
                # Create smoother, less erratic mouth movement
                time_factor = frames * 0.2  # Slower movement
                mouth_value = (
                    math.sin(time_factor) * 0.3 +
                    math.sin(time_factor * 1.5) * 0.15 +
                    random.uniform(-0.05, 0.05)  # Less randomness
                ) * base_intensity
                
                # Ensure mouth value stays in valid range
                mouth_value = max(0.0, min(1.0, mouth_value))
                
                # Add subtle eye blink occasionally (less frequent)
                eye_blink = 1.0
                if random.random() < 0.01:  # 1% chance per frame (reduced)
                    eye_blink = 0.3
                
                # Only send if parameters changed significantly
                current_params = {
                    "ParamMouthOpenY": round(mouth_value, 2),
                    "ParamEyeLOpen": round(eye_blink, 2),
                    "ParamEyeROpen": round(eye_blink, 2),
                }
                
                # Check if parameters changed enough to warrant sending
                should_send = False
                for param, value in current_params.items():
                    if param not in last_params or abs(last_params[param] - value) > 0.1:
                        should_send = True
                        break
                
                if should_send:
                    if self._send_multiple_parameters(current_params):
                        last_params = current_params.copy()
                    else:
                        # If send failed, break the animation loop
                        break
                
                frames += 1
                time.sleep(0.15)  # Slower animation: ~6.7 FPS to reduce connection stress
            
            # Return to neutral when done speaking
            if self.connected:
                self._set_neutral_pose()
        
        # Start animation in background thread
        if self.animation_thread and self.animation_thread.is_alive():
            self.is_speaking = False
            self.animation_thread.join(timeout=0.5)
            
        self.animation_thread = threading.Thread(target=_animate_mouth, daemon=True)
        self.animation_thread.start()

    def stop_speaking_animation(self):
        """Stop mouth animation"""
        self.is_speaking = False
        if self.animation_thread and self.animation_thread.is_alive():
            self.animation_thread.join(timeout=1.0)
        
        # Return to neutral pose
        if self.connected:
            self._set_neutral_pose()

    def show_emotion(self, emotion: str, intensity: float = 1.0):
        """
        Show different emotions through facial expressions
        
        Args:
            emotion: 'happy', 'sad', 'surprised', 'angry', 'neutral'
            intensity: 0.0 to 1.0
        """
        if not self.connected:
            return
            
        emotion_params = {}
        
        if emotion == "happy":
            emotion_params = {
                "ParamEyeLOpen": 0.6,  # Squinted eyes
                "ParamEyeROpen": 0.6,
                "ParamMouthForm": 1.0 * intensity,  # Smile
                "ParamBrowLY": 0.3 * intensity,    # Raised brows
                "ParamBrowRY": 0.3 * intensity,
            }
        elif emotion == "sad":
            emotion_params = {
                "ParamEyeLOpen": 0.8,
                "ParamEyeROpen": 0.8, 
                "ParamBrowLY": -0.5 * intensity,   # Lowered brows
                "ParamBrowRY": -0.5 * intensity,
                "ParamMouthForm": -0.8 * intensity, # Frown
            }
        elif emotion == "surprised":
            emotion_params = {
                "ParamEyeLOpen": 1.5 * intensity,  # Wide eyes
                "ParamEyeROpen": 1.5 * intensity,
                "ParamBrowLY": 0.8 * intensity,   # Raised brows
                "ParamBrowRY": 0.8 * intensity,
                "ParamMouthOpenY": 0.5 * intensity, # Open mouth
            }
        elif emotion == "thinking":
            emotion_params = {
                "ParamEyeBallX": 0.3 * intensity,  # Look to side
                "ParamBrowLY": 0.2 * intensity,   # Slight brow raise
                "ParamBodyAngleY": 5.0 * intensity, # Slight head tilt
            }
        else:  # neutral
            emotion_params = {
                "ParamEyeLOpen": 1.0,
                "ParamEyeROpen": 1.0,
                "ParamMouthForm": 0.0,
                "ParamBrowLY": 0.0,
                "ParamBrowRY": 0.0,
            }
        
        self._send_multiple_parameters(emotion_params)

    def idle_animation(self):
        """Start subtle idle animations (breathing, blinking, etc.) with optimized performance"""
        if not self.connected or self.is_speaking:
            return
            
        def _idle_loop():
            frame = 0
            last_params = {}
            
            while self.connected and not self.is_speaking:
                # Gentler breathing animation
                breath_cycle = math.sin(frame * 0.015) * 0.2  # Reduced intensity
                
                # Random blinking (less frequent)
                eye_state = 1.0
                if random.random() < 0.005:  # 0.5% chance per frame (reduced)
                    eye_state = 0.2
                
                # More subtle head movement
                head_x = math.sin(frame * 0.006) * 1.0  # Reduced intensity
                head_y = math.sin(frame * 0.008) * 0.8  # Reduced intensity
                
                # Only send if parameters changed significantly
                current_params = {
                    "ParamBodyAngleZ": round(breath_cycle, 2),
                    "ParamEyeLOpen": round(eye_state, 2),
                    "ParamEyeROpen": round(eye_state, 2),
                    "ParamBodyAngleX": round(head_x, 2),
                    "ParamBodyAngleY": round(head_y, 2),
                }
                
                # Check if parameters changed enough to warrant sending
                should_send = False
                for param, value in current_params.items():
                    if param not in last_params or abs(last_params[param] - value) > 0.1:
                        should_send = True
                        break
                
                if should_send:
                    if self._send_multiple_parameters(current_params):
                        last_params = current_params.copy()
                    else:
                        break  # Connection failed
                
                frame += 1
                time.sleep(0.25)  # Much slower: 4 FPS for idle to reduce connection stress
                
        idle_thread = threading.Thread(target=_idle_loop, daemon=True)
        idle_thread.start()
        
        idle_thread = threading.Thread(target=_idle_loop, daemon=True)
        idle_thread.start()

    def set_mouth(self, value: float):
        """Legacy method for backward compatibility"""
        self._send_parameter("ParamMouthOpenY", value)

    def close(self):
        """Close connection and cleanup"""
        self.is_speaking = False
        if self.connected and self.ws:
            try:
                # Return to neutral before closing
                self._set_neutral_pose()
                time.sleep(0.1)
                self.ws.close()
            except:
                pass
            self.connected = False

# Enhanced global connector with auto-reconnection
class EnhancedConnector:
    def __init__(self):
        self.connector = Live2DConnector()
        self.auto_reconnect = True
        
    def ensure_connected(self):
        """Ensure connection is active, reconnect if needed"""
        if not self.connector.connected and self.auto_reconnect:
            print("🔄 Attempting to reconnect to VTube Studio...")
            success = self.connector.connect()
            if success:
                # Restart idle animations after reconnection
                threading.Timer(1.0, self.connector.idle_animation).start()
            return success
        return self.connector.connected
    
    def speech_callback(self, event: str, data):
        """Callback for TTS events to sync with Live2D"""
        if not self.ensure_connected():
            return
            
        if event == "start":
            text_length = data
            self.connector.show_emotion("happy", 0.3)  # Slight smile when speaking
            self.connector.start_speaking_animation(text_length)
        elif event == "end":
            self.connector.stop_speaking_animation()
            self.connector.show_emotion("neutral")
            # Start idle animations after speaking
            threading.Timer(0.5, self.connector.idle_animation).start()
        elif event == "error":
            self.connector.stop_speaking_animation()
            self.connector.show_emotion("neutral")

# Global enhanced connector instance
enhanced_connector = EnhancedConnector()

# Legacy connector for backward compatibility
connector = enhanced_connector.connector
