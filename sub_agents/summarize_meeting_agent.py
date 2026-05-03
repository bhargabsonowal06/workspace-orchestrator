from google.adk.agents import Agent
from tools.calendar_tools import read_meeting_notes_tool
from prompts.instruction import SUMMARIZE_MEETING_INSTR

summarize_meeting_agent = Agent(
    name="summarize_meeting_agent",
    instruction=SUMMARIZE_MEETING_INSTR,
    tools=[read_meeting_notes_tool],
    description="Use this when the user asks for a summary, notes, or recording of a scheduled meeting."
)