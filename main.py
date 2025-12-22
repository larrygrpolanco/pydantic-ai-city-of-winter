import time
import random
from typing import List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.layout import Layout
from rich.markdown import Markdown
from rich.style import Style

# Initialize Rich Console
console = Console()

# ==========================================
# DATA STRUCTURES (The "Scroll")
# ==========================================

class Scene:
    def __init__(self, name: str, prompt: str):
        self.name = name
        self.prompt = prompt

class Location:
    def __init__(self, name: str, scenes: List[Scene]):
        self.name = name
        self.scenes = scenes

# The Map Data based on your text
ravenhall = Location(
    name="Ravenhall",
    scenes=[
        Scene("The Bridge", "Your face in the river"),
        Scene("Rose Gardens", "Beautiful / Legendary / Fierce"),
        Scene("Scrying Pool", "Reflections of the past"), # Extrapolated for variety
        Scene("The Menagerie", "A beast caged too long")   # Extrapolated for variety
    ]
)

# ==========================================
# AGENT DEFINITIONS
# ==========================================

class Agent:
    def __init__(self, name: str, title: str, color: str, personality_context: str):
        self.name = name
        self.title = title
        self.color = color
        self.context = personality_context
        self.notecard_traits = []

    def get_full_title(self):
        return f"{self.name}, {self.title}"

    def act_out_scene(self, location: Location, scene: Scene):
        """
        In a full version, this would send a prompt to an LLM:
        'You are {name}. You are at {location}. The scene is {scene}. 
        The prompt is {prompt}. Describe what happens.'
        """
        
        # SIMULATED RESPONSE for the prototype based on your rulebook examples
        response = ""
        
        if scene.name == "The Bridge":
            response = (
                f"I walk my horse across the polished stone. It is crowded. "
                f"Halfway across, I pause and lean over the rail. "
                f"*Action: {scene.prompt}* -> I see my reflection. "
                f"My skin is dark brown, my eyes are warrior's eyes. "
                f"I think, 'How did I ever get to be this old?'"
            )
        elif scene.name == "Rose Gardens":
            response = (
                f"I look out at the crowd gathering in the gardens. "
                f"I step onto the balcony. *Action: {scene.prompt}* -> "
                f"I wave as the crowd cheers, trying to look the part of a hero, "
                f"but inside I feel the weight of the Magus's expectations."
            )
        else:
            response = f"I explore the {scene.name}. It makes me think of {scene.prompt}."
        
        return response

    def speak(self, text: str):
        """Formats the output using Rich"""
        style = Style(color=self.color)
        panel = Panel(
            Text(text, style="white"),
            title=f"[{self.color}]{self.name}[/]",
            subtitle=f"[{self.color} dim]{self.title}[/]",
            border_style=self.color,
            padding=(1, 2)
        )
        console.print(panel)
        time.sleep(1.5) # Pacing

# ==========================================
# THE GAME ENGINE
# ==========================================

class GameEngine:
    def __init__(self):
        self.agents = []
        self.magus_location = ravenhall
        self.turn_count = 0

    def add_agent(self, agent: Agent):
        self.agents.append(agent)

    def display_introduction(self):
        intro_text = """
# FALL OF MAGIC
*Magic is dying, and the Magus is dying with it. We travel together to the realm of Umbra where magic was born.*
        """
        console.print(Panel(Markdown(intro_text), style="bold white on black", border_style="white"))
        time.sleep(2)

    def display_map_state(self):
        console.print(f"\n[bold italic]The Magus is currently at: {self.magus_location.name}[/]\n")
        scene_list = ", ".join([f"[{i+1}] {s.name}" for i, s in enumerate(self.magus_location.scenes)])
        console.print(Panel(f"Available Scenes: {scene_list}", title="The Map", border_style="dim white"))
        time.sleep(1)

    def play_turn(self):
        # Determine whose turn it is
        active_agent = self.agents[self.turn_count % len(self.agents)]
        
        console.print(f"\n[bold]>> Turn: {active_agent.get_full_title()}[/bold]")
        time.sleep(1)

        # 1. Agent chooses a scene (Simulated randomness)
        chosen_scene = random.choice(self.magus_location.scenes)
        
        console.print(f"[dim]...{active_agent.name} places their token on {chosen_scene.name}...[/dim]")
        time.sleep(1)

        # 2. Agent describes the scene + Uses Prompt
        narrative = active_agent.act_out_scene(self.magus_location, chosen_scene)
        active_agent.speak(narrative)

        # 3. Trait assignment (Logic from rulebook)
        if "Rose Gardens" in chosen_scene.name:
            trait = "Legendary"
            target = self.agents[1] # Hardcoded for demo (Kabu)
            console.print(f"[italic cyan]System: {active_agent.name} grants the trait '{trait}' to {target.name}.[/italic cyan]\n")
            target.notecard_traits.append(trait)

        self.turn_count += 1

# ==========================================
# MAIN EXECUTION
# ==========================================

def main():
    game = GameEngine()

    # 1. Create Agents based on your provided text
    ellamura = Agent(
        name="Ellamura", 
        title="Knight of Stormguard", 
        color="dodger_blue1", 
        personality_context="Stoic, aging warrior, protective."
    )
    
    kabu = Agent(
        name="Kabu", 
        title="Apprentice of Ravenhall", 
        color="red", 
        personality_context="Young, naive, magical potential, feels pressure."
    )

    game.add_agent(ellamura)
    game.add_agent(kabu)

    # 2. Start Game
    game.display_introduction()
    
    # 3. Loop through a few turns
    game.display_map_state()
    
    # Turn 1: Ellamura at The Bridge
    # (In a real engine, we wouldn't force choices, but we force them here to match the example text)
    ravenhall.scenes = [Scene("The Bridge", "Your face in the river")] # Hack to force scene for demo
    game.play_turn()
    
    # Turn 2: Kabu at Rose Gardens
    ravenhall.scenes = [Scene("Rose Gardens", "Beautiful / Legendary / Fierce")] # Hack to force scene for demo
    game.play_turn()

    # Turn 3: Moving the Magus (Narrator/System Event)
    console.print(Panel("The Magus moves. We travel to the Oak Hills...", style="bold purple", width=50))
    time.sleep(2)
    
    # Simulate the conversation about the heat
    console.print("[dim]Scene: Traveling through Oak Hills in the heat...[/dim]")
    
    kabu.speak("Magus, this is terrible, can we stop soon? I'm dying out here, and while I don't think she'd ever complain about it, I can tell that Ellamura is suffering as well!")
    
    console.print(Panel(
        "The Magus looks perplexed, then realizes. 'Of course Apprentice, we will stop. I am sorry, I forget sometimes what it was like to be...'", 
        title="The Magus", border_style="purple"
    ))

if __name__ == "__main__":
    main()