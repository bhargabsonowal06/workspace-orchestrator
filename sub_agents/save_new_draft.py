from google.adk.agents import Agent
from tools.gmail_tools import save_new_draft_tool
from prompts.instruction import SAVE_NEW_DRAFT_INSTR

save_new_draft = Agent(
    name="save_new_draft",
    instruction=SAVE_NEW_DRAFT_INSTR,
    tools=[save_new_draft_tool]
)