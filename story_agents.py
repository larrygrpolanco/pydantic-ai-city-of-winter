from typing import List, Optional
from PySide6.QtCore import QObject, Signal, QThread
from llm_client import LLMClient
import time

class Agent:
    def __init__(self, name: str, title: str, personality: str):
        self.name = name
        self.title = title
        self.personality = personality
        # Traits will be added here in future versions based on rules.txt
        self.traits: List[str] = [] 

    def get_context(self) -> str:
        return (
            f"You are {self.name}, {self.title}.\n"
            f"Personality: {self.personality}.\n"
            f"You are participating in a collaborative storytelling game called 'Fall of Magic'.\n"
            f"Speak in character. Keep responses concise (2-3 sentences max) to allow for rapid turn-taking.\n"
            f"Do not assume the actions of others. Describe your own actions and thoughts."
        )

# Simple data structures to represent the world (aligned with rules.txt)
class Scene:
    def __init__(self, name: str, prompt: str):
        self.name = name
        self.prompt = prompt

class Location:
    def __init__(self, name: str, scenes: List[Scene]):
        self.name = name
        self.scenes = scenes

class StoryOrchestrator(QObject):
    # Signals to update UI
    new_message = Signal(str, str) # agent_name, message
    active_agent_changed = Signal(str) # agent_name
    finished = Signal()

    def __init__(self):
        super().__init__()
        self.client = LLMClient()
        self.agents: List[Agent] = []
        self.running = False
        self.history: List[str] = []
        
        # Setup initial simplified world state (Ravenhall)
        self.current_location = Location(
            "Ravenhall",
            [
                Scene("The Bridge", "Your face in the river"),
                Scene("Rose Gardens", "Beautiful / Legendary / Fierce"),
            ]
        )
        self.current_scene_index = 0
        self.turn_count = 0

    def add_agent(self, agent: Agent):
        self.agents.append(agent)

    def stop(self):
        self.running = False

    def run_turn(self):
        """Executes a single turn of the conversation."""
        if not self.agents:
            return

        current_agent = self.agents[self.turn_count % len(self.agents)]
        self.active_agent_changed.emit(current_agent.name)
        
        # Simple logic: Cycle through scenes for now
        scene = self.current_location.scenes[self.current_scene_index % len(self.current_location.scenes)]
        
        # Construct Prompt
        story_so_far = "\n".join(self.history[-5:]) # Last 5 turns for context
        
        prompt = (
            f"Current Location: {self.current_location.name}\n"
            f"Current Scene: {scene.name}\n"
            f"Story Prompt: {scene.prompt}\n\n"
            f"Recent History:\n{story_so_far}\n\n"
            f"It is your turn. Describe what you do or say."
        )

        response = self.client.generate_response(prompt, current_agent.get_context())
        
        # Clean response
        clean_response = response.strip()
        
        # Update state
        self.history.append(f"{current_agent.name}: {clean_response}")
        self.new_message.emit(current_agent.name, clean_response)
        
        self.turn_count += 1
        # Change scene every round of all agents
        if self.turn_count % len(self.agents) == 0:
            self.current_scene_index += 1

# Worker thread to keep UI responsive
class StoryThread(QThread):
    def __init__(self, orchestrator: StoryOrchestrator):
        super().__init__()
        self.orchestrator = orchestrator

    def run(self):
        self.orchestrator.running = True
        while self.orchestrator.running:
            self.orchestrator.run_turn()
            time.sleep(2) # Natural pause between turns
        self.orchestrator.finished.emit()
