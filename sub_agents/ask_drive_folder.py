from google.adk.agents import Agent
from tools.drive_tools import list_drive_folders_tool
from prompts.instruction import ASK_DRIVE_FOLDER_INSTR

ask_drive_folder = Agent(
    name="ask_drive_folder",
    instruction=ASK_DRIVE_FOLDER_INSTR,
    tools=[list_drive_folders_tool],
    description="Use this when the user wants to save an attachment but hasn't picked a folder yet."
)