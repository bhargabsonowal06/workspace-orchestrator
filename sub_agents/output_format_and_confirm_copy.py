from google.adk.agents import Agent
from prompts.instruction import OUTPUT_FORMAT_CONFIRM_INSTR

output_format_and_confirm_copy = Agent(
    name="output_format_and_confirm", 
    instruction=OUTPUT_FORMAT_CONFIRM_INSTR
)