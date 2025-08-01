"""Pytest configuration and fixtures."""

import pytest
import tempfile
import os
from unittest.mock import MagicMock
from src.config import AppConfig


@pytest.fixture
def app_config():
    """Provide default application configuration for tests."""
    return AppConfig()


@pytest.fixture
def temp_dir():
    """Provide temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield tmp_dir


@pytest.fixture
def mock_audio_device():
    """Mock audio device for testing."""
    mock_device = MagicMock()
    mock_device.name = "Test Audio Device"
    mock_device.max_input_channels = 2
    mock_device.default_samplerate = 44100
    return mock_device


@pytest.fixture
def sample_audio_data():
    """Provide sample audio data for testing."""
    import numpy as np
    # Generate 1 second of sine wave at 440Hz
    sample_rate = 16000
    duration = 1.0
    frequency = 440.0
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    audio_data = np.sin(2 * np.pi * frequency * t).astype(np.float32)
    return audio_data


@pytest.fixture
def sample_text():
    """Provide sample text for translation testing."""
    return "Hola, este es un texto de prueba para traducir."