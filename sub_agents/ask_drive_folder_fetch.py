from google.adk.agents import Agent
from tools.drive_tools import list_drive_folders_tool
from prompts.instruction import ASK_DRIVE_FOLDER_FETCH_INSTR

ask_drive_folder_fetch = Agent(
    name="ask_drive_folder_fetch",
    instruction=ASK_DRIVE_FOLDER_FETCH_INSTR,
    tools=[list_drive_folders_tool],

    description="Use this agent ONLY when the user wants to attach a file from Google Drive but has NOT specified a folder name yet."
)