"""Main entry point for the subtitle translator application."""

import sys
from PySide6.QtWidgets import QApplication
from src.gui.main_window import MainWindow


def main():
    """Main application entry point."""
    app = QApplication(sys.argv)
    app.setApplicationName("Live Subtitle Translator")
    app.setApplicationVersion("1.0.0")
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    print("Live Subtitle Translator started")
    print("REAL MODE: Requires microphone and audio system")
    print("Click 'Start Recording' to begin capturing audio and generating subtitles")
    
    # Run the application
    sys.exit(app.exec())


if __name__ == "__main__":
    main()