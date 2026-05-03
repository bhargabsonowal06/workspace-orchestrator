from google.adk.agents import Agent
from prompts.instruction import SUMMARISE_CONTENT_INSTR

summarise_content = Agent(
    name="summarise_content", 
    instruction=SUMMARISE_CONTENT_INSTR
)