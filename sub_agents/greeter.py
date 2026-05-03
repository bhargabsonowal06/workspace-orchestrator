from google.adk.agents import Agent
from prompts.instruction import GREETER_INSTR

greeter_agent = Agent(
    name="greeter_agent",
    instruction=GREETER_INSTR
)