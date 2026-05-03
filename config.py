import os
from dotenv import load_dotenv

# Load the variables from the .env file into the environment
load_dotenv()

# Assign the variables to Python constants for easy importing
PROJECT_ID = os.getenv("GCP_PROJECT_ID")
REGION = os.getenv("GCP_REGION")
MODEL_ID = os.getenv("MODEL_ID", "gemini-2.5-flash")

# Define the OAuth 2.0 Scopes required for the Gmail tools
# 'https://mail.google.com/' grants full access to read, compose, draft, and send emails
SCOPES = [
    'https://mail.google.com/',
    'https://www.googleapis.com/auth/drive.file',
    'https://www.googleapis.com/auth/calendar.events'
]

# Validation check to ensure the .env file is loaded properly
if not PROJECT_ID:
    raise ValueError("GCP_PROJECT_ID is missing. Please check your .env file.")