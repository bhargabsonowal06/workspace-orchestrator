import os
import base64
from email.message import EmailMessage
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Import your SCOPES from your config file
from config import SCOPES

def authenticate_gmail():
    """
    Handles OAuth2.0 authentication and creates the Gmail service.
    Requires a 'credentials.json' file downloaded from GCP Console.
    Generates a 'token.json' file locally upon first successful login.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first time.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Token refresh failed, re-authenticating: {e}")
                os.remove('token.json')
                return authenticate_gmail()
        else:
            if not os.path.exists('credentials.json'):
                raise FileNotFoundError("Missing 'credentials.json'. Please download your OAuth client ID JSON from Google Cloud Console and place it in the root directory.")
            
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
            
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
            
    return build('gmail', 'v1', credentials=creds)


def list_emails_tool() -> str:
    """
    Fetches the 10 most recent unread emails from the INBOX.
    Returns a formatted string containing the ID, Sender, and Subject.
    """
    try:
        service = authenticate_gmail()
        results = service.users().messages().list(
            userId='me', 
            labelIds=['INBOX', 'UNREAD'], 
            maxResults=10
        ).execute()
        
        messages = results.get('messages', [])
        
        if not messages:
            return "You have no new unread emails in your inbox."

        email_data = []
        for msg in messages:
            msg_data = service.users().messages().get(
                userId='me', 
                id=msg['id'], 
                format='metadata', 
                metadataHeaders=['Subject', 'From']
            ).execute()
            
            headers = msg_data['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
            
            email_data.append(f"ID: {msg['id']} | From: {sender} | Subject: {subject}")
        
        return "\n".join(email_data)
    
    except Exception as e:
        return f"Error fetching emails: {str(e)}"


def retrieve_email_tool(message_id: str) -> str:
    """Retrieves the full snippet and lists any attachments."""
    try:
        service = authenticate_gmail()
        message = service.users().messages().get(
            userId='me', id=message_id, format='full'
        ).execute()
        
        snippet = message.get('snippet', 'No text content available.')
        payload = message.get('payload', {})
        
        # Helper function to dig through nested email parts
        def find_attachments(parts):
            attachments = []
            for part in parts:
                if part.get('filename') and part.get('body', {}).get('attachmentId'):
                    attachments.append(f"Filename: {part['filename']} | Attachment ID: {part['body']['attachmentId']}")
                if 'parts' in part:
                    attachments.extend(find_attachments(part['parts']))
            return attachments

        # Look for attachments in the payload
        parts = payload.get('parts', [payload])
        found_attachments = find_attachments(parts)
        
        result = f"Content for Message ID {message_id}:\n\n{snippet}\n\n"
        if found_attachments:
            result += "--- ATTACHMENTS FOUND ---\n" + "\n".join(found_attachments)
        else:
            result += "--- NO ATTACHMENTS ---"
            
        return result
        
    except Exception as e:
        return f"Error retrieving email details: {str(e)}"

def save_to_draft_tool(original_message_id: str, formatted_body: str, drive_file_id: str = None) -> str:
    """
    Creates a draft reply permanently attached to the correct email thread.
    Requires the ID of the email being replied to, and the final body text.
    Can optionally attach a file from Google Drive.
    """
    try:
        service = authenticate_gmail()
        
        # 1. Fetch the original message to grab the exact headers and threadId
        original_msg = service.users().messages().get(
            userId='me', id=original_message_id, format='metadata', 
            metadataHeaders=['Subject', 'From', 'Message-ID', 'References']
        ).execute()
        
        headers = original_msg['payload']['headers']
        thread_id = original_msg['threadId']
        
        # Extract necessary threading data
        original_subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
        original_from = next((h['value'] for h in headers if h['name'] == 'From'), '')
        msg_id_header = next((h['value'] for h in headers if h['name'] == 'Message-ID'), '')
        references = next((h['value'] for h in headers if h['name'] == 'References'), '')

        # 2. Construct the reply EmailMessage
        message = EmailMessage()
        message.set_content(formatted_body)
        
        # Automatically route it back to the original sender
        message['To'] = original_from
        message['From'] = 'me'
        
        # Format the subject properly
        if not original_subject.lower().startswith('re:'):
            message['Subject'] = f"Re: {original_subject}"
        else:
            message['Subject'] = original_subject
            
        # Add the hidden threading headers required by Gmail
        message['In-Reply-To'] = msg_id_header
        message['References'] = f"{references} {msg_id_header}" if references else msg_id_header

        # --- NEW ATTACHMENT LOGIC ---
        if drive_file_id and drive_file_id.lower() != 'none':
            # Assumes get_drive_file_for_attachment is imported at the top of the file
            from tools.drive_tools import get_drive_file_for_attachment
            file_bytes, filename, mime_type = get_drive_file_for_attachment(drive_file_id)
            maintype, subtype = mime_type.split('/', 1) if '/' in mime_type else ('application', 'octet-stream')
            message.add_attachment(file_bytes, maintype=maintype, subtype=subtype, filename=filename)
        # ----------------------------

        # 3. Encode and save to Gmail Drafts
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        draft_body = {
            'message': {
                'raw': encoded_message,
                'threadId': thread_id  # <--- This forces it into the existing UI thread
            }
        }
            
        draft = service.users().drafts().create(userId="me", body=draft_body).execute()
        return f"Draft successfully attached to thread. Draft ID: {draft['id']}"
        
    except Exception as e:
        return f"Failed to save draft: {str(e)}"

def send_draft_tool(draft_id: str) -> str:
    """
    Sends a previously saved draft using its Draft ID.
    """
    try:
        service = authenticate_gmail()
        sent = service.users().drafts().send(
            userId='me', 
            body={'id': draft_id}
        ).execute()
        
        return f"Successfully sent draft {draft_id}. Output Message ID: {sent['id']}"
        
    except Exception as e:
        return f"Failed to send draft: {str(e)}"


def save_new_draft_tool(to_address: str, subject: str, formatted_body: str) -> str:
    """
    Creates a brand new draft email (NOT a reply).
    Requires the recipient email address, a subject line, and the body text.
    """
    try:
        service = authenticate_gmail()
        message = EmailMessage()
        message.set_content(formatted_body)
        
        message['To'] = to_address
        message['From'] = 'me'
        message['Subject'] = subject

        # --- NEW ATTACHMENT LOGIC ---
        if drive_file_id and drive_file_id.lower() != 'none':
            file_bytes, filename, mime_type = get_drive_file_for_attachment(drive_file_id)
            maintype, subtype = mime_type.split('/', 1) if '/' in mime_type else ('application', 'octet-stream')
            message.add_attachment(file_bytes, maintype=maintype, subtype=subtype, filename=filename)
        # ----------------------------

        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        draft_body = {
            'message': {
                'raw': encoded_message
            }
        }
            
        draft = service.users().drafts().create(userId="me", body=draft_body).execute()
        return f"New draft successfully created. Draft ID: {draft['id']}"
        
    except Exception as e:
        return f"Failed to save new draft: {str(e)}"



def request_notes_access_tool(organizer_email: str, meeting_title: str) -> str:
    """Sends an email to the organizer requesting access to the meeting notes."""
    try:
        service = authenticate_gmail()
        from email.message import EmailMessage
        
        message = EmailMessage()
        message.set_content(
            f"Hi,\n\nI was unable to attend the meeting and would like to review the summary. "
            f"Could you please grant me viewer access to the meeting notes for '{meeting_title}'?\n\nThank you!"
        )
        
        message['To'] = organizer_email
        message['From'] = 'me'
        message['Subject'] = f"Requesting access to meeting notes: {meeting_title}"
        
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        send_request = {'raw': encoded_message}
        
        # We use messages().send() here to send it immediately without saving a draft
        service.users().messages().send(userId="me", body=send_request).execute()
        
        return f"Successfully sent an access request email to {organizer_email}."
    except Exception as e:
        return f"Failed to send request: {str(e)}"