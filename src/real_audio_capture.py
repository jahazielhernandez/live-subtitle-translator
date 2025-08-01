"""Real-time audio capture without mock fallback."""

import threading
import time
import queue
import numpy as np
from typing import Optional, Callable

try:
    import sounddevice as sd
except ImportError:
    raise ImportError(
        "sounddevice is required for audio capture. Install with: pip install sounddevice\n"
        "On Windows: Install Microsoft Visual C++ Redistributable\n"
        "On Linux: sudo apt-get install portaudio19-dev\n"
        "On macOS: brew install portaudio"
    )


class RealAudioCapture:
    """Real-time audio capture for production use."""
    
    def __init__(self, sample_rate: int = 16000, callback: Optional[Callable] = None):
        self.sample_rate = sample_rate
        self.callback = callback
        self.audio_queue = queue.Queue()
        self.is_recording = False
        self.stream = None
        
        # Verify audio system is working
        try:
            devices = sd.query_devices()
            input_devices = [d for d in devices if d['max_input_channels'] > 0]
            if not input_devices:
                raise RuntimeError("No audio input devices found")
        except Exception as e:
            raise RuntimeError(f"Audio system initialization failed: {e}")
        
    def start_capture(self, device_id: Optional[int] = None):
        """Start real audio capture."""
        if self.is_recording:
            return
            
        self.is_recording = True
        
        def audio_callback(indata, frames, time_info, status):
            """Callback for audio stream."""
            if status:
                print(f"Audio callback status: {status}")
            
            # Convert to mono if needed
            if len(indata.shape) > 1 and indata.shape[1] > 1:
                audio_data = np.mean(indata, axis=1)
            else:
                audio_data = indata[:, 0] if len(indata.shape) > 1 else indata
                
            self.audio_queue.put(audio_data.copy())
            
            if self.callback:
                self.callback(audio_data)
        
        try:
            self.stream = sd.InputStream(
                device=device_id,
                channels=1,
                samplerate=self.sample_rate,
                blocksize=1024,
                callback=audio_callback,
                dtype=np.float32
            )
            self.stream.start()
            print(f"Audio capture started - Sample rate: {self.sample_rate}Hz")
            
            # Get device info
            if device_id is not None:
                device_info = sd.query_devices(device_id)
                print(f"Using device: {device_info['name']}")
            else:
                default_device = sd.query_devices(kind='input')
                print(f"Using default device: {default_device['name']}")
            
        except Exception as e:
            self.is_recording = False
            raise RuntimeError(f"Failed to start audio capture: {e}")
            
    def stop_capture(self):
        """Stop audio capture."""
        self.is_recording = False
        
        if self.stream:
            self.stream.stop()
            self.stream.close()
            self.stream = None
            
        print("Audio capture stopped")
        
    def get_audio_chunk(self, timeout: float = 1.0) -> Optional[np.ndarray]:
        """Get next audio chunk from queue."""
        try:
            return self.audio_queue.get(timeout=timeout)
        except queue.Empty:
            return None
            
    def get_buffer_audio(self, duration: float) -> np.ndarray:
        """Collect audio for specified duration."""
        chunks = []
        start_time = time.time()
        
        while time.time() - start_time < duration:
            chunk = self.get_audio_chunk(timeout=0.1)
            if chunk is not None:
                chunks.append(chunk)
                
        if chunks:
            return np.concatenate(chunks)
        return np.array([])
        
    @staticmethod
    def list_audio_devices():
        """List available audio input devices."""
        try:
            devices = sd.query_devices()
            input_devices = []
            
            for i, device in enumerate(devices):
                if device['max_input_channels'] > 0:
                    input_devices.append({
                        'id': i,
                        'name': device['name'],
                        'channels': device['max_input_channels'],
                        'sample_rate': device['default_samplerate']
                    })
                    
            return input_devices
        except Exception as e:
            raise RuntimeError(f"Failed to list audio devices: {e}")
            
    @staticmethod
    def test_audio_system():
        """Test if audio system is working properly."""
        try:
            # Test device listing
            devices = RealAudioCapture.list_audio_devices()
            if not devices:
                return False, "No input devices found"
            
            # Test short recording
            test_capture = RealAudioCapture(sample_rate=16000)
            test_capture.start_capture()
            time.sleep(0.5)  # Record for 0.5 seconds
            audio_data = test_capture.get_buffer_audio(0.1)
            test_capture.stop_capture()
            
            if len(audio_data) == 0:
                return False, "No audio data captured"
                
            return True, f"Audio system working. Captured {len(audio_data)} samples"
            
        except Exception as e:
            return False, f"Audio test failed: {e}"