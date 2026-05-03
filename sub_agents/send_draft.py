from google.adk.agents import Agent
from tools.gmail_tools import send_draft_tool
from prompts.instruction import SEND_DRAFT_INSTR

send_draft = Agent(
    name="send_draft",
    instruction=SEND_DRAFT_INSTR,
    tools=[send_draft_tool]
)