from typing import List, Optional
from PySide6.QtCore import QObject, Signal, QThread
from llm_client import LLMClient
from models import Memory, AgentState, AgentAction, SceneContext
import time
import json

class Agent:
    def __init__(self, name: str, title: str, personality: str):
        self.name = name
        self.title = title
        self.personality = personality
        self.traits: List[str] = [] 
        self.memories: List[Memory] = []
        self.client = LLMClient() # Each agent can use the client logic, or prompt via orchestrator

    def get_context(self) -> str:
        memory_text = "\n".join([f"- {m.summary} (Importance: {m.importance})" for m in self.memories])
        return (
            f"You are {self.name}, {self.title}.\n"
            f"Personality: {self.personality}.\n"
            f"Memories:\n{memory_text}\n"
            f"You are participating in a collaborative storytelling game called 'Fall of Magic'.\n"
            f"Speak in character. Keep responses concise (2-3 sentences max).\n"
            f"Do not assume the actions of others. Describe your own actions and thoughts."
        )

    def reflect_on_scene(self, scene_name: str, story_log: str) -> Optional[Memory]:
        """Reflects on the recent events and potentially forms a memory."""
        prompt = (
            f"You have just finished the scene '{scene_name}'.\n"
            f"Here is what happened:\n{story_log}\n"
            f"Reflect on this. Did anything significant happen that changed you or that you should remember?\n"
            f"If yes, generate a Memory object. If not, generate a Memory with importance 0."
        )
        
        # We need a separate call for this. 
        # Note: In a real app we might optimize this to not run every time if unrelated.
        try:
            response_text = self.client.generate_response(prompt, self.get_context(), response_schema=Memory)
            memory_data = json.loads(response_text)
            memory = Memory(**memory_data)
            
            if memory.importance > 3: # Threshold for keeping a memory
                self.memories.append(memory)
                return memory
            return None
        except Exception as e:
            print(f"Failed to generate memory for {self.name}: {e}")
            return None

# Simple data structures to represent the world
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
    memory_formed = Signal(str, str) # agent_name, memory_summary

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
        self.director_note: Optional[str] = None

    def add_agent(self, agent: Agent):
        self.agents.append(agent)

    def stop(self):
        self.running = False

    def set_director_note(self, note: str):
        self.director_note = note

    def run_turn(self):
        """Executes a single turn of the conversation."""
        if not self.agents:
            return

        current_agent = self.agents[self.turn_count % len(self.agents)]
        self.active_agent_changed.emit(current_agent.name)
        
        # Logic: Cycle through scenes
        scene = self.current_location.scenes[self.current_scene_index % len(self.current_location.scenes)]
        
        # Construct Prompt
        story_so_far = "\n".join(self.history[-10:]) # Last 10 turns for context
        
        director_injection = ""
        if self.director_note:
            director_injection = f"\nDIRECTOR INTERVENTION: {self.director_note}\n(You MUST react to this intervention immediately.)"
            self.director_note = None # Consumed

        prompt = (
            f"Current Location: {self.current_location.name}\n"
            f"Current Scene: {scene.name}\n"
            f"Story Prompt: {scene.prompt}\n"
            f"{director_injection}\n"
            f"Recent History:\n{story_so_far}\n\n"
            f"It is your turn. Describe what you do or say."
        )

        try:
            response_text = self.client.generate_response(prompt, current_agent.get_context(), response_schema=AgentAction)
            action_data = json.loads(response_text)
            action = AgentAction(**action_data)
            
            # Update state
            message = action.text
            self.history.append(f"{current_agent.name}: {message}")
            self.new_message.emit(current_agent.name, message)
            
            self.turn_count += 1
            
            # Check for Scene Change (Every round of agents)
            if self.turn_count % len(self.agents) == 0:
                print("End of round, checking scene progression...")
                # In this simplified version, we change scene every 2 rounds to give time for reflection
                if self.turn_count % (len(self.agents) * 2) == 0:
                     self._handle_scene_change(scene.name)

        except Exception as e:
            print(f"Error in turn execution: {e}")
            # Fallback for robustness
            self.turn_count += 1

    def _handle_scene_change(self, finished_scene_name: str):
        """Trigger reflection and move to next scene."""
        print(f"Finishing scene: {finished_scene_name}")
        recent_log = "\n".join(self.history[-10:])
        
        for agent in self.agents:
            # Run reflection in main thread for now (blocking but safer)
            memory = agent.reflect_on_scene(finished_scene_name, recent_log)
            if memory:
                self.memory_formed.emit(agent.name, memory.summary)
        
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
