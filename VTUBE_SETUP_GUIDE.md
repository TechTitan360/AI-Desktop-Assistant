# 🎭 VTube Studio Setup Checklist

## Prerequisites ✅
- [ ] VTube Studio installed
- [ ] At least one .moc3 character model
- [ ] Webcam (optional, for face tracking)

## Basic Setup Steps

### 1. First Launch
- [ ] Open VTube Studio
- [ ] Allow camera permissions if prompted
- [ ] Skip face tracking setup for now (we'll use API control)

### 2. Load Your Character
- [ ] Click "Load Model" 
- [ ] Select a .moc3 file (either sample or your own)
- [ ] Character should appear on screen

### 3. Enable WebSocket API (CRITICAL for our AI assistant)
- [ ] Go to Settings (gear icon)
- [ ] Find "Plugins" or "API" section
- [ ] Enable "WebSocket API"
- [ ] Set port to 8001 (default)
- [ ] Note: Keep this setting enabled!

### 4. Basic Character Setup
- [ ] Adjust character size and position
- [ ] Test basic animations (blink, mouth movement)
- [ ] Save your scene/layout

### 5. Test with AI Assistant
- [ ] Keep VTube Studio running
- [ ] Launch your AI assistant (main.py)
- [ ] Look for "✅ Live2D Ready" in status bar
- [ ] Try speaking - character should animate!

## Troubleshooting

### If Live2D shows "❌ Live2D Offline":
1. Check VTube Studio is running
2. Verify WebSocket API is enabled (port 8001)
3. Check Windows firewall isn't blocking port 8001
4. Restart both VTube Studio and AI assistant

### If character doesn't animate during speech:
1. Verify model has mouth parameters (ParamMouthOpenY)
2. Check VTube Studio API logs for errors
3. Try different character model

### Performance Issues:
1. Lower VTube Studio quality settings
2. Close other unnecessary applications
3. Use simpler character models

## Recommended Settings for AI Assistant

### VTube Studio Settings:
- Quality: Medium (balance performance/quality)
- FPS: 30-60 (based on your system)
- WebSocket API: Enabled (port 8001)
- Face tracking: Disabled (we control via API)

### Character Requirements:
- Must have mouth parameters (ParamMouthOpenY minimum)
- Recommended parameters:
  - ParamEyeLOpen, ParamEyeROpen (blinking)
  - ParamBrowLY, ParamBrowRY (expressions)
  - ParamBodyAngleX, ParamBodyAngleY (head movement)

## Character Model Recommendations

### Free Options:
1. **VTube Studio Sample Models**
   - Akari (default character)
   - Good for testing

2. **BOOTH Free Models**
   - Search "Live2D 無料" (free)
   - Many creators offer free versions

3. **Nizima Live Sample**
   - High-quality sample models
   - Good parameter support

### Paid Options (if you want custom):
1. **BOOTH Premium Models** ($10-50)
2. **VGen Commissions** ($50-200)
3. **Fiverr Live2D Artists** ($30-100)

## Next Steps After Setup
1. Test basic functionality
2. Customize character expressions
3. Adjust AI assistant voice settings
4. Create your perfect anime companion!

## Files Location
- Place .moc3 files in: `AI-Desktop-Assistant/assets/models/`
- VTube Studio will read from its own Models folder
- Our AI assistant expects character.moc3 in assets/models/