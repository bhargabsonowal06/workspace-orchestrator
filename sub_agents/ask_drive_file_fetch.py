from google.adk.agents import Agent
from tools.drive_tools import list_drive_files_tool
from prompts.instruction import ASK_DRIVE_FILE_FETCH_INSTR

ask_drive_file_fetch = Agent(
    name="ask_drive_file_fetch",
    instruction=ASK_DRIVE_FILE_FETCH_INSTR,
    tools=[list_drive_files_tool],
    # --- NEW: Strict Router Description ---
    description="Use this agent ONLY when the user HAS specified a folder name, but has NOT yet selected the specific file to attach."
)