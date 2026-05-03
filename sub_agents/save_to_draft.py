from google.adk.agents import Agent
from tools.gmail_tools import save_to_draft_tool
from prompts.instruction import SAVE_TO_DRAFT_INSTR

save_to_draft = Agent(
    name="save_to_draft", 
    instruction=SAVE_TO_DRAFT_INSTR, 
    tools=[save_to_draft_tool]
)