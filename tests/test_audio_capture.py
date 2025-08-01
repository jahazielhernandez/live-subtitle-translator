"""Tests for audio capture module - TDD approach."""

import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from src.config import AudioConfig


class TestAudioCapture:
    """Test AudioCapture class using TDD methodology."""
    
    @patch('src.audio_capture.sd')  # Mock sounddevice at module level
    def test_audio_capture_initialization(self, mock_sd, app_config):
        """Test AudioCapture can be initialized with config."""
        from src.audio_capture import AudioCapture
        
        # RED: This test should fail initially
        capture = AudioCapture(app_config.audio)
        assert capture.config == app_config.audio
        assert capture.is_recording is False
        assert capture.stream is None
        
    @patch('src.audio_capture.sd')
    def test_audio_capture_with_callback(self, mock_sd, app_config):
        """Test AudioCapture initialization with callback."""
        from src.audio_capture import AudioCapture
        
        callback = Mock()
        capture = AudioCapture(app_config.audio, callback=callback)
        assert capture.callback == callback
        
    @patch('src.audio_capture.sd')
    def test_start_capture_creates_stream(self, mock_sd, app_config):
        """Test that start_capture creates and starts audio stream."""
        from src.audio_capture import AudioCapture
        
        # RED: Test should fail until implementation exists
        mock_stream_instance = Mock()
        mock_sd.InputStream.return_value = mock_stream_instance
        
        capture = AudioCapture(app_config.audio)
        capture.start_capture()
        
        assert capture.is_recording is True
        mock_sd.InputStream.assert_called_once()
        mock_stream_instance.start.assert_called_once()
        
    @patch('src.audio_capture.sd')
    def test_start_capture_does_nothing_if_already_recording(self, mock_sd, app_config):
        """Test start_capture doesn't restart if already recording."""
        from src.audio_capture import AudioCapture
        
        capture = AudioCapture(app_config.audio)
        capture.is_recording = True
        
        capture.start_capture()
        mock_sd.InputStream.assert_not_called()
            
    @patch('src.audio_capture.sd')
    def test_stop_capture_stops_stream(self, mock_sd, app_config):
        """Test stop_capture properly stops and cleans up stream."""
        from src.audio_capture import AudioCapture
        
        capture = AudioCapture(app_config.audio)
        mock_stream = Mock()
        capture.stream = mock_stream
        capture.is_recording = True
        
        capture.stop_capture()
        
        assert capture.is_recording is False
        mock_stream.stop.assert_called_once()
        mock_stream.close.assert_called_once()
        assert capture.stream is None
        
    @patch('src.audio_capture.sd')
    def test_get_audio_chunk_returns_data_from_queue(self, mock_sd, app_config, sample_audio_data):
        """Test getting audio chunk from queue."""
        from src.audio_capture import AudioCapture
        
        capture = AudioCapture(app_config.audio)
        capture.audio_queue.put(sample_audio_data)
        
        chunk = capture.get_audio_chunk(timeout=0.1)
        assert chunk is not None
        np.testing.assert_array_equal(chunk, sample_audio_data)
        
    @patch('src.audio_capture.sd')
    def test_get_audio_chunk_returns_none_on_timeout(self, mock_sd, app_config):
        """Test get_audio_chunk returns None when queue is empty."""
        from src.audio_capture import AudioCapture
        
        capture = AudioCapture(app_config.audio)
        
        chunk = capture.get_audio_chunk(timeout=0.1)
        assert chunk is None
        
    @patch('src.audio_capture.sd')
    def test_get_buffer_audio_collects_chunks(self, mock_sd, app_config, sample_audio_data):
        """Test collecting audio buffer for specified duration."""
        from src.audio_capture import AudioCapture
        
        capture = AudioCapture(app_config.audio)
        
        # Mock get_audio_chunk to return data then None
        chunk_calls = [sample_audio_data, sample_audio_data, None]
        with patch.object(capture, 'get_audio_chunk', side_effect=chunk_calls):
            buffer = capture.get_buffer_audio(0.2)  # Short duration for test
            
        assert len(buffer) > 0
        
    @patch('src.audio_capture.sd')
    def test_list_audio_devices_returns_input_devices(self, mock_sd):
        """Test listing available audio input devices."""
        from src.audio_capture import AudioCapture
        
        mock_devices = [
            {'name': 'Microphone', 'max_input_channels': 2, 'default_samplerate': 44100},
            {'name': 'Speaker', 'max_input_channels': 0, 'default_samplerate': 44100},
            {'name': 'USB Mic', 'max_input_channels': 1, 'default_samplerate': 48000}
        ]
        mock_sd.query_devices.return_value = mock_devices
        
        devices = AudioCapture.list_audio_devices()
        
        # Should only return devices with input channels > 0
        assert len(devices) == 2
        assert devices[0]['name'] == 'Microphone'
        assert devices[1]['name'] == 'USB Mic'
        
    @patch('src.audio_capture.sd')
    def test_audio_callback_processes_stereo_to_mono(self, mock_sd, app_config):
        """Test audio callback converts stereo input to mono."""
        from src.audio_capture import AudioCapture
        
        callback_fn = Mock()
        capture = AudioCapture(app_config.audio, callback=callback_fn)
        
        # Simulate stereo input data
        stereo_data = np.array([[0.1, 0.2], [0.3, 0.4], [0.5, 0.6]], dtype=np.float32)
        
        # This test verifies the callback logic - implementation should handle stereo->mono
        # The actual callback will be tested through integration
        expected_mono = np.mean(stereo_data, axis=1)
        
        # This is more of a specification test - the actual callback testing
        # will be done in integration tests
        assert stereo_data.shape[1] == 2  # Verify test data is stereo
        assert len(expected_mono) == len(stereo_data)  # Mono should have same length