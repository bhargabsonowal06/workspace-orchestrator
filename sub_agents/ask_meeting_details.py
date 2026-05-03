from google.adk.agents import Agent
from prompts.instruction import ASK_MEETING_DETAILS_INSTR

ask_meeting_details = Agent(
    name="ask_meeting_details",
    instruction=ASK_MEETING_DETAILS_INSTR,
    description="Use this when the user wants to schedule a meeting but is missing the title, date, time, or participant emails."
)