"""Configuration settings for the subtitle translator."""

import os
from dataclasses import dataclass, field
from typing import Dict

@dataclass
class AudioConfig:
    """Audio capture configuration."""
    sample_rate: int = 16000
    channels: int = 1
    chunk_size: int = 1024
    buffer_duration: float = 1.0  # seconds
    
@dataclass
class WhisperConfig:
    """Whisper STT configuration."""
    model_size: str = "base"  # tiny, base, small, medium, large
    device: str = "cpu"  # cpu, cuda
    compute_type: str = "int8"  # float16, int8, float32
    beam_size: int = 5
    language: str = "auto"
    
@dataclass
class TranslationConfig:
    """Translation model configuration."""
    model_name: str = "facebook/m2m100_418M"
    source_lang: str = "es"  # Spanish
    target_lang: str = "en"  # English
    device: str = "cpu"
    max_length: int = 512
    
@dataclass
class DisplayConfig:
    """Subtitle display configuration."""
    font_size: int = 24
    font_color: str = "white"
    bg_color: str = "black"
    bg_opacity: float = 0.7
    position_x: int = 100
    position_y: int = 100
    max_width: int = 800
    
@dataclass
class AppConfig:
    """Main application configuration."""
    audio: AudioConfig = AudioConfig()
    whisper: WhisperConfig = WhisperConfig()
    translation: TranslationConfig = TranslationConfig()
    display: DisplayConfig = DisplayConfig()
    
    # Language mappings for M2M100
    SUPPORTED_LANGUAGES: Dict[str, str] = field(default_factory=lambda: {
        "spanish": "es",
        "english": "en", 
        "french": "fr",
        "german": "de",
        "italian": "it",
        "portuguese": "pt",
        "chinese": "zh",
        "japanese": "ja",
        "korean": "ko",
        "russian": "ru"
    })
    
    @classmethod
    def load_from_file(cls, config_path: str = "config.yaml"):
        """Load configuration from YAML file."""
        # For now, return default config
        # TODO: Implement YAML loading
        return cls()