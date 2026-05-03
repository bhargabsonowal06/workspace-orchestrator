from google.adk.agents import Agent
from prompts.instruction import COMPOSE_NEW_EMAIL_INSTR

compose_new_email = Agent(
    name="compose_new_email",
    instruction=COMPOSE_NEW_EMAIL_INSTR
)