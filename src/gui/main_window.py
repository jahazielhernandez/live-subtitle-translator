"""Main window for subtitle translator."""

import sys
import threading
import time
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QTextEdit, QComboBox, QSlider,
    QGroupBox, QSpinBox
)
from PySide6.QtCore import QTimer, Signal, QObject, Qt, QThread
from PySide6.QtGui import QFont
from src.real_audio_capture import RealAudioCapture
from src.real_speech_to_text import RealSpeechToText


class AudioProcessor(QObject):
    """Worker class for processing audio in a separate thread."""
    
    text_ready = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.audio_capture = RealAudioCapture(sample_rate=16000)
        self.speech_to_text = RealSpeechToText(model_size="base")
        self.is_processing = False
        self.buffer_duration = 3.0  # seconds
        
    def start_processing(self):
        """Start audio processing."""
        self.is_processing = True
        
        # Load the speech-to-text model
        self.speech_to_text.load_model()
        
        # Start audio capture
        self.audio_capture.start_capture()
        
        # Start processing loop
        self.processing_thread = threading.Thread(target=self._processing_loop, daemon=True)
        self.processing_thread.start()
        
    def stop_processing(self):
        """Stop audio processing."""
        self.is_processing = False
        self.audio_capture.stop_capture()
        
    def _processing_loop(self):
        """Main processing loop."""
        while self.is_processing:
            try:
                # Collect audio buffer
                audio_buffer = self.audio_capture.get_buffer_audio(self.buffer_duration)
                
                if len(audio_buffer) > 0:
                    # Transcribe audio to text
                    text = self.speech_to_text.transcribe(audio_buffer)
                    
                    if text.strip():
                        self.text_ready.emit(text)
                        
                # Small delay to prevent excessive CPU usage
                time.sleep(1.0)
                
            except Exception as e:
                print(f"Processing error: {e}")
                time.sleep(1.0)


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.audio_processor = AudioProcessor()
        self.is_recording = False
        self.init_ui()
        self.connect_signals()
        
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Live Subtitle Translator")
        self.setGeometry(100, 100, 800, 600)
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Title
        title_label = QLabel("Live Subtitle Translator")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        main_layout.addWidget(title_label)
        
        # Control panel
        control_group = QGroupBox("Controls")
        control_layout = QHBoxLayout(control_group)
        
        # Start/Stop button
        self.record_button = QPushButton("Start Recording")
        self.record_button.setMinimumHeight(40)
        self.record_button.clicked.connect(self.toggle_recording)
        control_layout.addWidget(self.record_button)
        
        # Audio device selection
        device_label = QLabel("Audio Device:")
        control_layout.addWidget(device_label)
        
        self.device_combo = QComboBox()
        self.populate_audio_devices()
        control_layout.addWidget(self.device_combo)
        
        # Buffer duration
        buffer_label = QLabel("Buffer (sec):")
        control_layout.addWidget(buffer_label)
        
        self.buffer_spinbox = QSpinBox()
        self.buffer_spinbox.setRange(1, 10)
        self.buffer_spinbox.setValue(3)
        self.buffer_spinbox.valueChanged.connect(self.update_buffer_duration)
        control_layout.addWidget(self.buffer_spinbox)
        
        main_layout.addWidget(control_group)
        
        # Status
        self.status_label = QLabel("Status: Ready")
        main_layout.addWidget(self.status_label)
        
        # Subtitle display
        subtitle_group = QGroupBox("Live Subtitles")
        subtitle_layout = QVBoxLayout(subtitle_group)
        
        self.subtitle_display = QTextEdit()
        self.subtitle_display.setReadOnly(True)
        self.subtitle_display.setMaximumHeight(200)
        
        # Set subtitle font
        subtitle_font = QFont()
        subtitle_font.setPointSize(14)
        subtitle_font.setBold(True)
        self.subtitle_display.setFont(subtitle_font)
        
        # Style the subtitle display
        self.subtitle_display.setStyleSheet("""
            QTextEdit {
                background-color: black;
                color: white;
                border: 2px solid #333;
                padding: 10px;
            }
        """)
        
        subtitle_layout.addWidget(self.subtitle_display)
        main_layout.addWidget(subtitle_group)
        
        # Full transcript log
        log_group = QGroupBox("Transcript Log")
        log_layout = QVBoxLayout(log_group)
        
        self.transcript_log = QTextEdit()
        self.transcript_log.setReadOnly(True)
        log_layout.addWidget(self.transcript_log)
        
        # Clear log button
        clear_button = QPushButton("Clear Log")
        clear_button.clicked.connect(self.clear_log)
        log_layout.addWidget(clear_button)
        
        main_layout.addWidget(log_group)
        
    def populate_audio_devices(self):
        """Populate the audio device dropdown."""
        try:
            devices = RealAudioCapture.list_audio_devices()
        except Exception as e:
            # Show error dialog if audio system fails
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(
                self, 
                "Audio System Error", 
                f"Failed to initialize audio system:\n{e}\n\n"
                "Please ensure:\n"
                "- A microphone is connected\n"  
                "- Audio drivers are installed\n"
                "- No other applications are using the microphone"
            )
            devices = []
        
        for device in devices:
            self.device_combo.addItem(
                f"{device['name']} ({device['channels']} ch)", 
                device['id']
            )
            
    def connect_signals(self):
        """Connect signals and slots."""
        self.audio_processor.text_ready.connect(self.update_subtitles)
        
    def toggle_recording(self):
        """Toggle audio recording."""
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
            
    def start_recording(self):
        """Start audio recording and transcription."""
        self.is_recording = True
        self.record_button.setText("Stop Recording")
        self.record_button.setStyleSheet("background-color: #ff4444; color: white;")
        self.status_label.setText("Status: Recording and transcribing...")
        
        # Clear displays
        self.subtitle_display.clear()
        
        # Start audio processing
        self.audio_processor.start_processing()
        
    def stop_recording(self):
        """Stop audio recording."""
        self.is_recording = False
        self.record_button.setText("Start Recording")
        self.record_button.setStyleSheet("")
        self.status_label.setText("Status: Stopped")
        
        # Stop audio processing
        self.audio_processor.stop_processing()
        
    def update_buffer_duration(self, value):
        """Update buffer duration."""
        self.audio_processor.buffer_duration = float(value)
        
    def update_subtitles(self, text):
        """Update subtitle display with new text."""
        # Update current subtitle display
        self.subtitle_display.clear()
        self.subtitle_display.append(text)
        
        # Add to transcript log with timestamp
        timestamp = time.strftime("%H:%M:%S")
        self.transcript_log.append(f"[{timestamp}] {text}")
        
        # Auto-scroll to bottom
        cursor = self.transcript_log.textCursor()
        cursor.movePosition(cursor.End)
        self.transcript_log.setTextCursor(cursor)
        
    def clear_log(self):
        """Clear the transcript log."""
        self.transcript_log.clear()
        
    def closeEvent(self, event):
        """Handle window close event."""
        if self.is_recording:
            self.stop_recording()
        event.accept()