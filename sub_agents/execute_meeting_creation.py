from google.adk.agents import Agent
from tools.calendar_tools import create_meeting_tool
from prompts.instruction import EXECUTE_MEETING_CREATION_INSTR

execute_meeting_creation = Agent(
    name="execute_meeting_creation",
    instruction=EXECUTE_MEETING_CREATION_INSTR,
    tools=[create_meeting_tool],
    description="Use this ONLY after the user has explicitly confirmed the meeting details. Creates the event and generates the Google Meet link."
)