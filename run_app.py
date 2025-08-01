#!/usr/bin/env python3
"""Script to run the live subtitle translator application."""

import sys
import os

def main():
    """Run the application with proper environment setup."""
    print("🎤 Live Subtitle Translator")
    print("=" * 40)
    print()
    print("Features available:")
    print("✅ Real-time audio capture")
    print("✅ Speech-to-text with Whisper")
    print("✅ Live subtitle display")
    print("✅ PySide6 modern GUI")
    print()
    
    # Check dependencies
    print("Checking dependencies...")
    
    try:
        from src.simple_audio_capture import _check_sounddevice
        if _check_sounddevice():
            print("✅ Real audio capture available")
        else:
            print("⚠️  Using mock audio (PortAudio not available)")
    except Exception as e:
        print(f"⚠️  Audio check failed: {e}")
    
    try:
        from src.simple_speech_to_text import _check_whisper
        if _check_whisper():
            print("✅ Whisper model available")
        else:
            print("⚠️  Using mock transcription")
    except Exception as e:
        print(f"⚠️  Whisper check failed: {e}")
    
    print()
    print("Starting application...")
    print()
    print("Instructions:")
    print("1. Click 'Start Recording' to begin")
    print("2. Speak into your microphone")
    print("3. Watch live subtitles appear")
    print("4. Use mock mode if no microphone available")
    print()
    
    # Run the main application
    try:
        from src.main import main as app_main
        app_main()
    except KeyboardInterrupt:
        print("\nApplication stopped by user")
    except Exception as e:
        print(f"Error running application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()