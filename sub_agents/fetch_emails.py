from google.adk.agents import Agent
from tools.gmail_tools import list_emails_tool
from prompts.instruction import FETCH_EMAILS_INSTR

fetch_emails = Agent(
    name="fetch_emails",
    instruction=FETCH_EMAILS_INSTR,
    tools=[list_emails_tool]
)