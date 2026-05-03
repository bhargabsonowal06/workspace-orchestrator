from google.adk.agents import Agent
from tools.drive_tools import save_attachment_to_drive_tool
from prompts.instruction import EXECUTE_DRIVE_SAVE_INSTR

execute_drive_save = Agent(
    name="execute_drive_save",
    instruction=EXECUTE_DRIVE_SAVE_INSTR,
    tools=[save_attachment_to_drive_tool],
    description="Use this when the user has confirmed the folder name where they want to save the attachment."
)