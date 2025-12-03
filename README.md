# pydantic-ai-city-of-winter

## Project Blueprint: The Prospero Engine

### Core Concept
A human-in-the-loop multi-agent simulation.

**The "Fish Tank" Model:** The User defines the parameters of the environment (The Tank) and drops in a specific narrative prompt (The Food). The Agents (The Fish) react dynamically to the prompt and each other until the scene resolves.

## 1. The Data Structure (Pydantic Models)

We will use [`Pydantic`](https://docs.pydantic.dev/) to enforce strict typing. This prevents the LLM from hallucinating game mechanics (e.g., inventing new suits or ages).

```python
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

class TraditionCard(BaseModel):
    suit: Literal["Ox", "Lion", "Umbra"]
    prompt: str  # e.g., "A gift of bread"

class Memory(BaseModel):
    scene_name: str
    emotional_summary: str  # "I felt small before the Lions."
    associated_card: Optional[str]

class AgentState(BaseModel):
    name: str  # e.g., "Apple"
    role: Literal["Child", "Youth", "Parent", "Elder"]
    traits: List[str]  # ["Protective", "Skeptical"]
    hand: List[TraditionCard]
    memories: List[Memory]
    
class SceneContext(BaseModel):
    location: str  # "Cloud Citadel"
    active_characters: List[str]
    goal: str  # "Convince the Lion Guard to let us pass."
    director_note: str  # The User's "Food" prompt
```

## 2. The Agent Tools (The Constraints)

The Agents are not allowed to just "talk." They must use Tools to interact with the simulation. This forces the structure you want (20 words or less, specific actions).

### Tool 1: `narrate_beat`

**Description:** Use this to advance the story.

**Arguments:**
- `text` (string): The narrative content (Max 30 words).
- `mode` (enum): `["In_Character_Dialogue", "Action_Description", "Play_NPC"]`
- `focus` (string): Who is the subject? (Self, Another PC, or Environment).

### Tool 2: `consult_tradition`

**Description:** Check your hand of cards to see if a Tradition applies to the current situation.

**Arguments:** `card_name`

### Tool 3: `end_turn`

**Description:** Pass the narrative baton to the next agent.

## 3. The Architecture (The Loop)

We will use a Round-Robin loop with a Director Interruption capability.

### Phase 1: The Setup (User Action)

The CLI asks the User to configure the "Fish Tank":

1. Select Location: Cloud Citadel
2. Select Interaction: Witness or Share? → Share
3. Select Character: Apple
4. Select Card: "A Gift of Bread"
5. The Director's Note (The Food): The User inputs the context
   - Input: "Apple is using the bread to bribe the guard, but she is resentful about giving away our food."

### Phase 2: The Simulation (Agent Action)

The System constructs the [`SceneContext`](README.md:33) and passes it to the Agents.

- **Turn 1 (Apple Agent):** Receives context. Sees "Resentful" in the note.
  - Action: Calls `narrate_beat(mode="Action_Description", text="I thrust the loaf into the guard's hands, crushing the crust. My stomach growls.")`

- **Turn 2 (Chayote Agent):** Receives the context + Apple's action.
  - Action: Calls `narrate_beat(mode="In_Character_Dialogue", text="Apple, hush. It is a small price for safety.")`

- **Turn 3 (Apple Agent):**
  - Action: Calls `narrate_beat(mode="Play_NPC", text="The Lion Guard sniffs the bread suspiciously, ignoring Chayote.")`

**Constraint:** The loop runs for a pre-set number of beats (e.g., 4) OR until the User hits [Space] to intervene.

### Phase 3: The Director's Review

At the end of the beats, the simulation pauses. The User (Director) has three options via CLI:

- **"Keep Going":** The Agents continue for another round
- **"Nudge":** The User injects a new [`director_note`](README.md:37) (e.g., "The Umbra darkens the sky.") and the loop continues
- **"Cut/End Scene":** The scene concludes

## 4. The End Game: Memory & Migration

This is the "Deep" part of your prototype.

**Trigger:** The User initiates "Migration to the City."

**Logic:**
1. The Agent retrieves its [`AgentState`](README.md:26) (specifically Age and memories)
2. The Algorithm:
   - If `len(memories) > Age_Marks`: The Agent must delete memories
   - The Agent is prompted: "You are [Role]. You have [N] slots. Here are your memories. Which do you keep to define your future self? Which do you leave behind?"
3. **Output:** The Agent generates a summary of what was lost
   - Example: "I kept the memory of the Lion Guard, for it taught me caution. I forgot the Song of the Village; it was too heavy to carry up the mountain."

## 5. Technical Stack for the Challenge

### UI: [`rich`](https://github.com/Textualize/rich) library
- Use `rich.layout` to split the screen
- Top: Context/Goal display
- Middle: The "Script" (Agent outputs)
- Bottom: Input box for the Director

### Brain: [`PydanticAI`](https://docs.pydantic.dev/pydantic-ai/) (Recommended)
- It is very new but specifically designed to wrap Pydantic models around LLM calls, making it perfect for enforcing your "Card" and "Character" schemas
- Alternatively, LangChain with structured output, but PydanticAI is cleaner for this specific "code-heavy" approach