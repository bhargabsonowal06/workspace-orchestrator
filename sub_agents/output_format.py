from google.adk.agents import Agent
from prompts.instruction import OUTPUT_FORMAT_INSTR

output_format = Agent(
    name="output_format", 
    instruction=OUTPUT_FORMAT_INSTR
)