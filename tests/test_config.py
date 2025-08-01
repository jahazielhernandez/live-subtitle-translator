"""Tests for configuration module."""

import pytest
from src.config import AppConfig, AudioConfig, WhisperConfig, TranslationConfig, DisplayConfig


class TestAudioConfig:
    """Test AudioConfig class."""
    
    def test_default_values(self):
        """Test default configuration values."""
        config = AudioConfig()
        assert config.sample_rate == 16000
        assert config.channels == 1
        assert config.chunk_size == 1024
        assert config.buffer_duration == 1.0


class TestWhisperConfig:
    """Test WhisperConfig class."""
    
    def test_default_values(self):
        """Test default whisper configuration."""
        config = WhisperConfig()
        assert config.model_size == "base"
        assert config.device == "cpu"
        assert config.compute_type == "int8"
        assert config.beam_size == 5
        assert config.language == "auto"


class TestTranslationConfig:
    """Test TranslationConfig class."""
    
    def test_default_values(self):
        """Test default translation configuration."""
        config = TranslationConfig()
        assert config.model_name == "facebook/m2m100_418M"
        assert config.source_lang == "es"
        assert config.target_lang == "en"
        assert config.device == "cpu"
        assert config.max_length == 512


class TestDisplayConfig:
    """Test DisplayConfig class."""
    
    def test_default_values(self):
        """Test default display configuration."""
        config = DisplayConfig()
        assert config.font_size == 24
        assert config.font_color == "white"
        assert config.bg_color == "black"
        assert config.bg_opacity == 0.7
        assert config.position_x == 100
        assert config.position_y == 100
        assert config.max_width == 800


class TestAppConfig:
    """Test main AppConfig class."""
    
    def test_app_config_creation(self):
        """Test creating app configuration."""
        config = AppConfig()
        assert isinstance(config.audio, AudioConfig)
        assert isinstance(config.whisper, WhisperConfig)
        assert isinstance(config.translation, TranslationConfig)
        assert isinstance(config.display, DisplayConfig)
        
    def test_supported_languages(self):
        """Test supported languages mapping."""
        config = AppConfig()
        assert "spanish" in config.SUPPORTED_LANGUAGES
        assert "english" in config.SUPPORTED_LANGUAGES
        assert config.SUPPORTED_LANGUAGES["spanish"] == "es"
        assert config.SUPPORTED_LANGUAGES["english"] == "en"
        
    def test_load_from_file_returns_default(self):
        """Test loading config from file returns default for now."""
        config = AppConfig.load_from_file("nonexistent.yaml")
        assert isinstance(config, AppConfig)