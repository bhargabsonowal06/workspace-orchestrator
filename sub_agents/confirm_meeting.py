from google.adk.agents import Agent
from prompts.instruction import CONFIRM_MEETING_INSTR

confirm_meeting = Agent(
    name="confirm_meeting",
    instruction=CONFIRM_MEETING_INSTR,
    description="Use this when all meeting details are present, but the user hasn't explicitly said 'yes' or 'send it' yet."
)