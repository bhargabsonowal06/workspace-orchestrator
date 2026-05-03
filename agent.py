import sys
import os
from google.adk.agents import Agent, SequentialAgent
from google.genai import types
from config import MODEL_ID

# Ensure Python can resolve local directory imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# 1. Import Prompts
from prompts.instruction import ROOT_ORCHESTRATOR_INSTR, GMAIL_ROUTER_INSTR, MEET_ROUTER_INSTR

# 2. Import Sub-Agents
from sub_agents.fetch_emails import fetch_emails
from sub_agents.read_email import read_email
from sub_agents.retrieve_email import retrieve_email
from sub_agents.summarise_content import summarise_content
from sub_agents.output_format import output_format
from sub_agents.compose_reply import compose_reply
from sub_agents.save_to_draft import save_to_draft
from sub_agents.output_format_and_confirm import output_format_and_confirm
from sub_agents.send_draft import send_draft
from sub_agents.greeter import greeter_agent
from sub_agents.ask_reply_context import ask_reply_context
from sub_agents.ask_new_email_context import ask_new_email_context
from sub_agents.compose_new_email import compose_new_email
from sub_agents.save_new_draft import save_new_draft
from sub_agents.output_format_and_confirm_copy import output_format_and_confirm_copy
from sub_agents.ask_drive_folder import ask_drive_folder
from sub_agents.execute_drive_save import execute_drive_save
from sub_agents.ask_drive_folder_fetch import ask_drive_folder_fetch
from sub_agents.ask_drive_file_fetch import ask_drive_file_fetch
from sub_agents.ask_meeting_details import ask_meeting_details
from sub_agents.confirm_meeting import confirm_meeting
from sub_agents.execute_meeting_creation import execute_meeting_creation
from sub_agents.respond_to_invite_agent import respond_to_invite_agent
from sub_agents.list_invites_agent import list_invites_agent
from sub_agents.list_scheduled_agent import list_scheduled_agent
from sub_agents.reschedule_meeting_agent import reschedule_meeting_agent
from sub_agents.summarize_meeting_agent import summarize_meeting_agent
from sub_agents.request_access_agent import request_access_agent

# ==============================================================================
# SEQUENTIAL UNITS (The Workflows)
# ==============================================================================
read_email_unit = SequentialAgent(
    name="ReadEmailUnit",
    sub_agents=[read_email, retrieve_email, summarise_content, output_format],
    description="Executes sequentially when the user wants to see the details, content, or summary of a specific email."
)

reply_email_unit = SequentialAgent(
    name="ReplyEmailUnit",
    sub_agents=[compose_reply, save_to_draft, output_format_and_confirm],
    description="Use this ONLY when the user provides rough text and asks to reply. DO NOT use if the user hasn't provided what to say."
)

compose_email_unit = SequentialAgent(
    name="ComposeEmailUnit",
    # Notice we reuse output_format_and_confirm!
    sub_agents=[compose_new_email, save_new_draft, output_format_and_confirm_copy],
    description="Use this ONLY when the user provides the recipient and text to compose a BRAND NEW email."
)

# ==============================================================================
# DOMAIN ROUTERS (The Department Heads)
# ==============================================================================
gmail_agent = Agent(
    name="GmailAgent",
    model=MODEL_ID,
    instruction=GMAIL_ROUTER_INSTR,
    # The Gmail Agent has access to the standalone tasks AND the sequential units
    sub_agents=[
        fetch_emails, 
        read_email_unit, 
        ask_reply_context,
        reply_email_unit, 
        ask_new_email_context,
        compose_email_unit,
        send_draft,
        ask_drive_folder,
        execute_drive_save,
        ask_drive_file_fetch,
        ask_drive_folder_fetch
    ]
)

# meet_agent = Agent(...) # Placeholder for future development

meet_agent = Agent(
    name="MeetAgent",
    model=MODEL_ID,
    instruction=MEET_ROUTER_INSTR,
    sub_agents=[
        list_invites_agent,
        list_scheduled_agent,
        ask_meeting_details,       # <--- Added
        confirm_meeting,           # <--- Added
        execute_meeting_creation,  # <--- Added
        respond_to_invite_agent,
        reschedule_meeting_agent,
        summarize_meeting_agent,
        request_access_agent
    ]
)

# ==============================================================================
# ROOT AGENT (The Master Orchestrator)
# ==============================================================================
root_agent = Agent(
    name="MasterOrchestrator",
    model=MODEL_ID,
    instruction=ROOT_ORCHESTRATOR_INSTR,
    # The Root Agent ONLY sees the Domain Routers
    sub_agents=[
        gmail_agent,
        greeter_agent,
        meet_agent
    ],
    generate_content_config=types.GenerateContentConfig(temperature=0)
)

