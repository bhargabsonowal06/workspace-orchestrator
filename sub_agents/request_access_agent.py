from google.adk.agents import Agent
from tools.gmail_tools import request_notes_access_tool
from prompts.instruction import REQUEST_ACCESS_INSTR

request_access_agent = Agent(
    name="request_access_agent",
    instruction=REQUEST_ACCESS_INSTR,
    tools=[request_notes_access_tool],
    description="Use this ONLY when the user says 'yes' after being told they don't have permission to view meeting notes."
)