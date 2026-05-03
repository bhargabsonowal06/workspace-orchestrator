from google.adk.agents import Agent
from prompts.instruction import ASK_NEW_EMAIL_CONTEXT_INSTR

ask_new_email_context = Agent(
    name="ask_new_email_context",
    instruction=ASK_NEW_EMAIL_CONTEXT_INSTR,
    description="Use this agent when the user wants to compose a NEW email but hasn't provided the recipient, subject, or body context."
)