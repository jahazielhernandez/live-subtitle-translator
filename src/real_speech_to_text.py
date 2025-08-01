"""Real speech-to-text without mock fallback."""

import numpy as np
from typing import Optional, Dict, Union

try:
    from faster_whisper import WhisperModel
except ImportError:
    raise ImportError(
        "faster-whisper is required for speech recognition. Install with: pip install faster-whisper\n"
        "This requires CUDA for GPU acceleration (optional) or runs on CPU."
    )


class RealSpeechToText:
    """Real speech-to-text engine using faster-whisper."""
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize speech-to-text engine.
        
        Args:
            model_size: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
        """
        self.model_size = model_size
        self.model: Optional[WhisperModel] = None
        
        # Validate model size
        valid_sizes = ["tiny", "base", "small", "medium", "large", "large-v2", "large-v3"]
        if model_size not in valid_sizes:
            raise ValueError(f"Invalid model size '{model_size}'. Must be one of: {valid_sizes}")
        
    def load_model(self) -> bool:
        """Load the speech-to-text model."""
        try:
            print(f"Loading Whisper model: {self.model_size}")
            print("This may take a few minutes on first run (downloading model)...")
            
            # Try GPU first, fallback to CPU
            device = "cpu"
            compute_type = "int8"
            
            # Check if CUDA is available (basic check)
            try:
                import torch
                if torch.cuda.is_available():
                    device = "cuda"
                    compute_type = "float16"
                    print("CUDA detected, using GPU acceleration")
            except ImportError:
                pass
            
            self.model = WhisperModel(
                self.model_size,
                device=device,
                compute_type=compute_type
            )
            print(f"Whisper model loaded successfully on {device}")
            return True
            
        except Exception as e:
            print(f"Error loading Whisper model: {e}")
            raise RuntimeError(f"Failed to load speech recognition model: {e}")
        
    def transcribe(self, audio: np.ndarray, language: Optional[str] = None) -> str:
        """
        Transcribe audio to text.
        
        Args:
            audio: Audio data as numpy array
            language: Language code (None for auto-detection)
            
        Returns:
            Transcribed text
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")
            
        try:
            # Convert audio to the format expected by faster-whisper
            audio_data = audio.astype(np.float32)
            
            # Only transcribe if we have enough audio (at least 0.5 seconds)
            min_length = int(0.5 * 16000)  # 0.5 seconds at 16kHz
            if len(audio_data) < min_length:
                return ""
            
            # Transcribe audio
            segments, info = self.model.transcribe(
                audio_data,
                beam_size=1,  # Faster transcription
                language=language,
                condition_on_previous_text=False  # Each chunk is independent
            )
            
            # Combine all segments into full text
            full_text = ""
            for segment in segments:
                full_text += segment.text
                
            return full_text.strip()
            
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""
            
    def transcribe_with_info(
        self, 
        audio: np.ndarray, 
        language: Optional[str] = None
    ) -> Dict[str, Union[str, float]]:
        """
        Transcribe audio with additional information.
        
        Args:
            audio: Audio data as numpy array
            language: Language code (None for auto-detection)
            
        Returns:
            Dict with text, detected language, and confidence
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")
            
        try:
            audio_data = audio.astype(np.float32)
            
            min_length = int(0.5 * 16000)
            if len(audio_data) < min_length:
                return {"text": "", "language": "unknown", "confidence": 0.0}
            
            segments, info = self.model.transcribe(
                audio_data,
                beam_size=1,
                language=language,
                condition_on_previous_text=False
            )
            
            full_text = ""
            for segment in segments:
                full_text += segment.text
                
            return {
                "text": full_text.strip(),
                "language": info.language if info else "unknown",
                "confidence": info.language_probability if info else 0.0
            }
            
        except Exception as e:
            print(f"Transcription error: {e}")
            return {"text": "", "language": "unknown", "confidence": 0.0}
            
    def transcribe_with_timestamps(
        self, 
        audio: np.ndarray, 
        language: Optional[str] = None
    ) -> list:
        """
        Transcribe audio with timestamp information.
        
        Args:
            audio: Audio data as numpy array
            language: Language code (None for auto-detection)
            
        Returns:
            List of segments with text, start, and end timestamps
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")
            
        try:
            audio_data = audio.astype(np.float32)
            
            segments, _ = self.model.transcribe(
                audio_data,
                beam_size=1,
                language=language,
                condition_on_previous_text=False
            )
            
            result = []
            for segment in segments:
                result.append({
                    "text": segment.text,
                    "start": segment.start, 
                    "end": segment.end
                })
                
            return result
            
        except Exception as e:
            print(f"Transcription error: {e}")
            return []
            
    @staticmethod
    def get_available_models():
        """Get list of available Whisper models."""
        return ["tiny", "base", "small", "medium", "large", "large-v2", "large-v3"]
        
    @staticmethod
    def test_model(model_size: str = "tiny"):
        """Test if the model can be loaded and used."""
        try:
            stt = RealSpeechToText(model_size)
            stt.load_model()
            
            # Create test audio (1 second of silence)
            test_audio = np.zeros(16000, dtype=np.float32)
            result = stt.transcribe(test_audio)
            
            return True, f"Model {model_size} working (result: '{result}')"
            
        except Exception as e:
            return False, f"Model test failed: {e}"