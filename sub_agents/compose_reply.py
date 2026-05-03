from google.adk.agents import Agent
from prompts.instruction import COMPOSE_REPLY_INSTR

compose_reply = Agent(
    name="compose_reply", 
    instruction=COMPOSE_REPLY_INSTR
)
