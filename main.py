import sys
from PySide6.QtWidgets import QApplication
from story_agents import Agent, StoryOrchestrator
from story_ui import StoryWindow
from dotenv import load_dotenv

def main():
    # Load env vars
    load_dotenv()
    
    app = QApplication(sys.argv)
    
    # Setup Orchestrator
    orchestrator = StoryOrchestrator()
    
    # Create Agents based on rules.txt
    ellamura = Agent(
        name="Ellamura", 
        title="Knight of Stormguard", 
        personality="Stoic, aging warrior, protective. Deeply loyal to the Magus."
    )
    
    kabu = Agent(
        name="Kabu", 
        title="Apprentice of Ravenhall", 
        personality="Young, naive, magical potential. Feels pressure to succeed. Curious."
    )
    
    orchestrator.add_agent(ellamura)
    orchestrator.add_agent(kabu)
    
    # Setup Window
    window = StoryWindow(orchestrator)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
