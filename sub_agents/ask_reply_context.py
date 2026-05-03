from google.adk.agents import Agent
from prompts.instruction import ASK_REPLY_CONTEXT_INSTR

ask_reply_context = Agent(
    name="ask_reply_context",
    instruction=ASK_REPLY_CONTEXT_INSTR,
    description="Use this agent when the user wants to reply to an email BUT has not yet told you what to write."
)