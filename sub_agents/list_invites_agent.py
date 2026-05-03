from google.adk.agents import Agent
from tools.calendar_tools import list_calendar_events_tool # <--- Import your custom tool
from prompts.instruction import LIST_INVITES_INSTR

list_invites_agent = Agent(
    name="list_invites_agent",
    instruction=LIST_INVITES_INSTR,
    tools=[list_calendar_events_tool], # <--- Replace the string with the actual tool
    description="Use this to find meetings the user hasn't responded to yet."
)