"""Tests for speech-to-text module - TDD approach."""

import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from src.config import WhisperConfig


class TestSpeechToText:
    """Test SpeechToText engine using TDD methodology."""
    
    @patch('src.speech_to_text.WhisperModel')
    def test_speech_to_text_initialization(self, mock_whisper_model, app_config):
        """Test SpeechToText can be initialized with config."""
        from src.speech_to_text import SpeechToText
        
        stt = SpeechToText(app_config.whisper)
        assert stt.config == app_config.whisper
        assert stt.model is None
        
    @patch('src.speech_to_text.WhisperModel')
    def test_load_model_creates_whisper_instance(self, mock_whisper_model, app_config):
        """Test that load_model creates WhisperModel instance."""
        from src.speech_to_text import SpeechToText
        
        mock_model = Mock()
        mock_whisper_model.return_value = mock_model
        
        stt = SpeechToText(app_config.whisper)
        stt.load_model()
        
        mock_whisper_model.assert_called_once_with(
            app_config.whisper.model_size,
            device=app_config.whisper.device,
            compute_type=app_config.whisper.compute_type
        )
        assert stt.model == mock_model
        
    @patch('src.speech_to_text.WhisperModel')
    def test_transcribe_audio_returns_text(self, mock_whisper_model, app_config, sample_audio_data):
        """Test transcribing audio returns text."""
        from src.speech_to_text import SpeechToText
        
        # Mock whisper model and its transcribe method
        mock_model = Mock()
        mock_segment1 = Mock()
        mock_segment1.text = "Hello world"
        mock_segment2 = Mock() 
        mock_segment2.text = " this is a test"
        
        mock_transcribe_result = [mock_segment1, mock_segment2]
        mock_model.transcribe.return_value = (mock_transcribe_result, None)
        mock_whisper_model.return_value = mock_model
        
        stt = SpeechToText(app_config.whisper)
        stt.load_model()
        
        result = stt.transcribe(sample_audio_data)
        
        assert result == "Hello world this is a test"
        mock_model.transcribe.assert_called_once()
        
    @patch('src.speech_to_text.WhisperModel')
    def test_transcribe_with_language_detection(self, mock_whisper_model, app_config, sample_audio_data):
        """Test transcription with automatic language detection."""
        from src.speech_to_text import SpeechToText
        
        mock_model = Mock()
        mock_segment = Mock()
        mock_segment.text = "Hola mundo"
        mock_transcribe_result = [mock_segment]
        
        mock_info = Mock()
        mock_info.language = "es"
        mock_info.language_probability = 0.95
        mock_model.transcribe.return_value = (mock_transcribe_result, mock_info)
        mock_whisper_model.return_value = mock_model
        
        stt = SpeechToText(app_config.whisper)
        stt.load_model()
        
        result = stt.transcribe(sample_audio_data, return_language=True)
        
        assert result["text"] == "Hola mundo"
        assert result["language"] == "es"
        assert result["confidence"] == 0.95
        
    @patch('src.speech_to_text.WhisperModel')
    def test_transcribe_fails_gracefully_without_model(self, mock_whisper_model, app_config, sample_audio_data):
        """Test transcription fails gracefully if model not loaded."""
        from src.speech_to_text import SpeechToText
        
        stt = SpeechToText(app_config.whisper)
        # Don't load model
        
        with pytest.raises(RuntimeError, match="Model not loaded"):
            stt.transcribe(sample_audio_data)
            
    @patch('src.speech_to_text.WhisperModel')
    def test_model_size_validation(self, mock_whisper_model, app_config):
        """Test that invalid model sizes are handled."""
        from src.speech_to_text import SpeechToText
        
        # This should work with valid model sizes
        valid_sizes = ["tiny", "base", "small", "medium", "large"]
        for size in valid_sizes:
            config = WhisperConfig(model_size=size)
            stt = SpeechToText(config)
            assert stt.config.model_size == size
            
    @patch('src.speech_to_text.WhisperModel')
    def test_transcribe_with_timestamps(self, mock_whisper_model, app_config, sample_audio_data):
        """Test transcription with timestamp information."""
        from src.speech_to_text import SpeechToText
        
        mock_model = Mock()
        mock_segment1 = Mock()
        mock_segment1.text = "Hello"
        mock_segment1.start = 0.0
        mock_segment1.end = 1.5
        
        mock_segment2 = Mock()
        mock_segment2.text = " world"
        mock_segment2.start = 1.5
        mock_segment2.end = 3.0
        
        mock_transcribe_result = [mock_segment1, mock_segment2]
        mock_model.transcribe.return_value = (mock_transcribe_result, None)
        mock_whisper_model.return_value = mock_model
        
        stt = SpeechToText(app_config.whisper)
        stt.load_model()
        
        result = stt.transcribe_with_timestamps(sample_audio_data)
        
        assert len(result) == 2
        assert result[0]["text"] == "Hello"
        assert result[0]["start"] == 0.0
        assert result[0]["end"] == 1.5
        assert result[1]["text"] == " world"
        assert result[1]["start"] == 1.5
        assert result[1]["end"] == 3.0