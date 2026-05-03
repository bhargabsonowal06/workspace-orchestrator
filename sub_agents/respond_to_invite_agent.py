from google.adk.agents import Agent
from tools.calendar_tools import respond_to_invite_tool
from prompts.instruction import RESPOND_INVITE_INSTR

respond_to_invite_agent = Agent(
    name="respond_to_invite_agent",
    instruction=RESPOND_INVITE_INSTR,
    tools=[respond_to_invite_tool],
    description="Use this when the user asks to accept, decline, or tentatively accept a specific meeting invite."
)