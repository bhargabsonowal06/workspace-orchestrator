from google.adk.agents import Agent
from prompts.instruction import READ_EMAIL_INSTR

read_email = Agent(
    name="read_email", 
    instruction=READ_EMAIL_INSTR
)