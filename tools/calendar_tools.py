import datetime
from googleapiclient.discovery import build
from tools.gmail_tools import authenticate_gmail
from googleapiclient.errors import HttpError
from tools.drive_tools import authenticate_drive

def authenticate_calendar():
    """Reuses the existing OAuth token for Google Calendar."""
    creds = authenticate_gmail()._http.credentials
    return build('calendar', 'v3', credentials=creds)

def list_calendar_events_tool(days_ahead: int = 7) -> str:
    """
    Fetches the user's calendar events and categorizes them by response status.
    This provides the raw data the LLM uses to distinguish 'Scheduled' from 'Invites'.
    """
    try:
        service = authenticate_calendar()
        
        # Calculate time range
        now = datetime.datetime.utcnow().isoformat() + 'Z'  # 'Z' indicates UTC time
        end_time = (datetime.datetime.utcnow() + datetime.timedelta(days=days_ahead)).isoformat() + 'Z'

        events_result = service.events().list(
            calendarId='primary', timeMin=now, timeMax=end_time,
            singleEvents=True, orderBy='startTime'
        ).execute()
        
        events = events_result.get('items', [])
        if not events:
            return "No upcoming events found."

        result_lines = []
        for event in events:
            # Extract basic info
            event_id = event['id']
            title = event.get('summary', 'Untitled Meeting')
            start = event['start'].get('dateTime', event['start'].get('date'))
            organizer = event.get('organizer', {}).get('email', 'Unknown')
            
            # Figure out the user's invite status
            my_status = 'ACCEPTED' # Default if they created it
            attendees = event.get('attendees', [])
            for attendee in attendees:
                if attendee.get('self'):
                    my_status = attendee.get('responseStatus', 'needsAction').upper()

            result_lines.append(f"ID: {event_id} | Title: '{title}' | Time: {start} | Organizer: {organizer} | My Status: {my_status}")

        return "\n".join(result_lines)

    except Exception as e:
        return f"Error fetching calendar: {str(e)}"

def respond_to_invite_tool(event_id: str, response: str) -> str:
    """
    Changes the user's RSVP status for a specific meeting.
    Response must be 'accepted', 'declined', or 'tentative'.
    """
    try:
        service = authenticate_calendar()
        
        # Get the event, update our attendee status, and save it
        event = service.events().get(calendarId='primary', eventId=event_id).execute()
        
        for attendee in event.get('attendees', []):
            if attendee.get('self'):
                attendee['responseStatus'] = response.lower()
                break
                
        service.events().update(calendarId='primary', eventId=event_id, body=event).execute()
        return f"Successfully marked invite as {response.upper()}."

    except Exception as e:
        return f"Error responding to invite: {str(e)}"

def create_meeting_tool(title: str, start_iso: str, end_iso: str, attendee_emails: list) -> str:
    """
    Creates a new Google Meet event and sends invites.
    """
    try:
        service = authenticate_calendar()
        
        attendees = [{'email': email} for email in attendee_emails]
        
        event = {
            'summary': title,
            'start': {'dateTime': start_iso},
            'end': {'dateTime': end_iso},
            'attendees': attendees,
            # This automatically generates a Google Meet link!
            'conferenceData': {
                'createRequest': {
                    'requestId': f"req-{datetime.datetime.now().timestamp()}",
                    'conferenceSolutionKey': {'type': 'hangoutsMeet'}
                }
            }
        }

        # sendUpdates='all' triggers the email notifications to participants
        event = service.events().insert(
            calendarId='primary', body=event, 
            conferenceDataVersion=1, sendUpdates='all'
        ).execute()
        
        meet_link = event.get('hangoutLink', 'No link generated')
        return f"Meeting created successfully! Meet Link: {meet_link}"

    except Exception as e:
        return f"Error creating meeting: {str(e)}"

def reschedule_meeting_tool(event_id: str, new_start_iso: str, new_end_iso: str) -> str:
    """
    Updates the time of an existing calendar event.
    Requires the event_id and the new start and end times in ISO 8601 format.
    """
    try:
        service = authenticate_calendar()
        
        # We use patch instead of update to only modify the time fields
        body = {
            'start': {'dateTime': new_start_iso},
            'end': {'dateTime': new_end_iso}
        }
        
        updated_event = service.events().patch(
            calendarId='primary', 
            eventId=event_id, 
            body=body,
            sendUpdates='all' # Notifies all participants of the time change
        ).execute()
        
        return f"Meeting '{updated_event.get('summary')}' successfully rescheduled to {new_start_iso}."
        
    except Exception as e:
        return f"Failed to reschedule meeting: {str(e)}"



def read_meeting_notes_tool(event_id: str) -> str:
    """Fetches the meeting notes attached to an event and reads the text."""
    try:
        calendar_service = authenticate_calendar()
        drive_service = authenticate_drive()
        
        # 1. Fetch the event
        event = calendar_service.events().get(calendarId='primary', eventId=event_id).execute()
        organizer_email = event.get('organizer', {}).get('email', 'Unknown')
        meeting_title = event.get('summary', 'Untitled Meeting')
        attachments = event.get('attachments', [])
        
        if not attachments:
            return "No notes or recordings are attached to this meeting."
        
        # 2. Look for the Gemini Notes (Google Doc)
        doc_file_id = None
        for attachment in attachments:
            if 'document' in attachment.get('mimeType', '') or 'notes' in attachment.get('title', '').lower():
                doc_file_id = attachment.get('fileId')
                break
                
        if not doc_file_id:
            return "Found attachments, but no Google Docs containing meeting notes were found."
        
        # 3. Attempt to read the Drive file
        try:
            # Export the Google Doc as plain text
            request = drive_service.files().export_media(fileId=doc_file_id, mimeType='text/plain')
            content = request.execute().decode('utf-8')
            return f"Meeting Notes for '{meeting_title}':\n\n{content}"
            
        except HttpError as e:
            # Catch Permission Denied (403) or Not Found (404)
            if e.resp.status in [403, 404]:
                return f"ACCESS_DENIED. Organizer: {organizer_email}. Meeting: {meeting_title}"
            raise e

    except Exception as e:
        return f"Error fetching meeting notes: {str(e)}"