from google.adk.agents import Agent
from prompts.instruction import LIST_SCHEDULED_INSTR
from tools.calendar_tools import list_calendar_events_tool
list_scheduled_agent = Agent(
    name="list_scheduled_agent",
    instruction=LIST_SCHEDULED_INSTR,
    tools=[list_calendar_events_tool],
    description="Use this to show meetings the user has already accepted."
)