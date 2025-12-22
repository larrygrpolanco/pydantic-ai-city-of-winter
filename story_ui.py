from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QTextEdit, QPushButton, QLabel, QStatusBar
)
from PySide6.QtCore import Qt, Slot
from story_agents import StoryOrchestrator, StoryThread

class StoryWindow(QMainWindow):
    def __init__(self, orchestrator: StoryOrchestrator):
        super().__init__()
        self.orchestrator = orchestrator
        self.worker_thread = None
        
        self.setWindowTitle("Fall of Magic - Storyteller")
        self.resize(800, 600)
        
        # Central Widget & Layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Story Display
        self.story_display = QTextEdit()
        self.story_display.setReadOnly(True)
        self.story_display.setStyleSheet("font-size: 14px; padding: 10px;")
        layout.addWidget(self.story_display)
        
        # Controls
        controls_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("Start Journey")
        self.start_btn.clicked.connect(self.start_story)
        
        self.stop_btn = QPushButton("Pause")
        self.stop_btn.clicked.connect(self.stop_story)
        self.stop_btn.setEnabled(False)
        
        controls_layout.addWidget(self.start_btn)
        controls_layout.addWidget(self.stop_btn)
        layout.addLayout(controls_layout)
        
        # Status Bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready to begin.")
        
        # Connect Signals
        self.orchestrator.new_message.connect(self.append_message)
        self.orchestrator.active_agent_changed.connect(self.update_status)
        self.orchestrator.finished.connect(self.story_finished)

    @Slot()
    def start_story(self):
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.status_bar.showMessage("Starting story...")
        
        self.worker_thread = StoryThread(self.orchestrator)
        self.worker_thread.start()

    @Slot()
    def stop_story(self):
        if self.worker_thread and self.worker_thread.isRunning():
            self.orchestrator.stop()
            self.status_bar.showMessage("Stopping after current turn...")
            # Button state will update when thread finishes

    @Slot(str, str)
    def append_message(self, agent_name, message):
        color = "blue" if agent_name == "Ellamura" else "red"
        # Check if agent name is mapped to a color, otherwise default to black
        # Simple hardcoding for now based on known agents, could be dynamic later
        
        formatted_text = f"<b style='color:{color}'>{agent_name}:</b> {message}<br><br>"
        self.story_display.append(formatted_text)
        
        # Auto-scroll to bottom
        scrollbar = self.story_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    @Slot(str)
    def update_status(self, agent_name):
        self.status_bar.showMessage(f"Current Turn: {agent_name}")

    @Slot()
    def story_finished(self):
        self.status_bar.showMessage("Story paused.")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
