from google.adk.agents import Agent
from tools.calendar_tools import reschedule_meeting_tool
from prompts.instruction import RESCHEDULE_MEETING_INSTR

reschedule_meeting_agent = Agent(
    name="reschedule_meeting_agent",
    instruction=RESCHEDULE_MEETING_INSTR,
    tools=[reschedule_meeting_tool],
    description="Use this when the user wants to change the date or time of an existing meeting."
)