from google.adk.agents import Agent
from tools.gmail_tools import retrieve_email_tool
from prompts.instruction import RETRIEVE_EMAIL_INSTR

retrieve_email = Agent(
    name="retrieve_email", 
    instruction=RETRIEVE_EMAIL_INSTR, 
    tools=[retrieve_email_tool]
)