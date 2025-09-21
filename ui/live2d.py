# ui/live2d.py
"""
VTube Studio / Live2D connector stub.

If websocket client is available and VTube Studio websocket plugin is running,
it will attempt to connect and send simple SetParameter messages for mouth.
Otherwise methods are safe no-ops.
"""
import threading
import json
import time
import config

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

    def connect(self, timeout=3):
        if not VTS_AVAILABLE:
            print("VTube Studio websocket client not installed; Live2D will be disabled.")
            return
        try:
            self.ws = websocket.create_connection(self.ws_url, timeout=timeout)
            self.connected = True
            print("Connected to VTube Studio websocket.")
        except Exception as e:
            self.connected = False
            print("VTube Studio connect failed:", e)

    def set_mouth(self, value: float):
        """
        Send a SetParameter message to VTube Studio.
        Parameter ID depends on your model; common example: ParamMouthOpenY
        """
        if not self.connected:
            return
        try:
            msg = {
                "apiName": "VTubeStudioPublicAPI",
                "apiVersion": "1.0",
                "requestID": "setMouth",
                "messageType": "SetParameter",
                "data": {
                    "parameterId": "ParamMouthOpenY",
                    "value": float(value)
                }
            }
            with self._lock:
                self.ws.send(json.dumps(msg))
        except Exception as e:
            print("Live2D send error:", e)

    def close(self):
        if self.connected and self.ws:
            try:
                self.ws.close()
            except:
                pass
            self.connected = False

# Reusable global connector
connector = Live2DConnector()
