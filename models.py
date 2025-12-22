from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class Memory(BaseModel):
    """A specific event or realization the agent wants to remember."""
    scene_name: str = Field(description="The name of the scene where this memory occurred.")
    summary: str = Field(description="A concise summary of what happened and how it affected you.")
    emotional_impact: str = Field(description="The emotion associated with this memory.")
    importance: int = Field(description="How important this memory is to your character arc (1-10).")

class AgentState(BaseModel):
    """The full state of an agent, including their history."""
    name: str
    role: str
    traits: List[str]
    memories: List[Memory] = []

class SceneContext(BaseModel):
    """The current context passed to the agent for decision making."""
    location: str
    current_scene: str
    active_characters: List[str]
    story_so_far: str
    director_note: Optional[str] = Field(None, description="An adjustment or event injected by the Director (User).")

class AgentAction(BaseModel):
    """The structured response from an agent."""
    text: str = Field(description="The narrative text of what the agent says or does.")
    mode: Literal["In_Character_Dialogue", "Action_Description", "Play_NPC"] = Field(description="The type of action.")
    focus: str = Field(description="Who or what is the focus of this action.")
