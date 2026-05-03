import io
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload
from tools.gmail_tools import authenticate_gmail
from googleapiclient.http import MediaIoBaseDownload

def authenticate_drive():
    """Reuses the Gmail OAuth token to access Google Drive."""
    # Since authenticate_gmail handles the token.json lifecycle, we can just reuse it
    gmail_service = authenticate_gmail()
    return build('drive', 'v3', credentials=gmail_service._http.credentials)

def list_drive_folders_tool() -> str:
    """Returns a list of existing folders in the user's Google Drive."""
    try:
        service = authenticate_drive()
        results = service.files().list(
            q="mimeType='application/vnd.google-apps.folder' and trashed=false",
            fields="files(id, name)",
            pageSize=15
        ).execute()
        
        folders = results.get('files', [])
        if not folders:
            return "No folders found in Drive."
        
        return "\n".join([f"Folder: '{f['name']}' (ID: {f['id']})" for f in folders])
    except Exception as e:
        return f"Error fetching folders: {str(e)}"

def list_drive_files_tool(folder_name: str) -> str:
    """Finds a folder by name and lists all files inside it."""
    try:
        service = authenticate_drive()
        
        # 1. Find the Folder ID
        folder_query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        folder_results = service.files().list(q=folder_query, fields="files(id, name)").execute()
        folders = folder_results.get('files', [])
        
        if not folders:
            return f"Could not find a folder named '{folder_name}'."
        
        folder_id = folders[0]['id']
        
        # 2. List Files in that Folder
        file_query = f"'{folder_id}' in parents and trashed=false"
        file_results = service.files().list(q=file_query, fields="files(id, name, mimeType)", pageSize=20).execute()
        files = file_results.get('files', [])
        
        if not files:
            return f"The folder '{folder_name}' is empty."
            
        return "\n".join([f"File: '{f['name']}' (ID: {f['id']})" for f in files])
        
    except Exception as e:
        return f"Error fetching files: {str(e)}"

def get_drive_file_for_attachment(drive_file_id: str):
    """Helper function to download a file from Drive for an email attachment."""
    service = authenticate_drive()
    file_meta = service.files().get(fileId=drive_file_id, fields='name, mimeType').execute()
    mime_type = file_meta.get('mimeType', 'application/octet-stream')
    
    # Handle Google Workspace documents (they must be exported to be attached)
    if 'application/vnd.google-apps' in mime_type:
        export_mime = 'application/pdf'
        request = service.files().export_media(fileId=drive_file_id, mimeType=export_mime)
        mime_type = export_mime
        file_meta['name'] += '.pdf'
    else:
        request = service.files().get_media(fileId=drive_file_id)
        
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while done is False:
        status, done = downloader.next_chunk()
        
    return fh.getvalue(), file_meta['name'], mime_type

def save_attachment_to_drive_tool(message_id: str, attachment_id: str, filename: str, target_folder_name: str, create_new: bool) -> str:
    """
    Downloads an attachment from Gmail and uploads it to Drive.
    If create_new is True, it creates the folder first.
    """

    # --- DEBUG LINE: See exactly what the LLM is passing ---
    print(f"\n[DEBUG Tool Execution]")
    print(f"Message ID: {message_id}")
    print(f"Attachment ID length: {len(attachment_id)} chars")
    print(f"Attachment ID starts with: {attachment_id[:15]}...")
    # -------------------------------------------------------
    try:
        drive_service = authenticate_drive()
        gmail_service = authenticate_gmail()

        folder_id = None
        
        # 1. Handle Folder Logic
        if create_new:
            folder_metadata = {'name': target_folder_name, 'mimeType': 'application/vnd.google-apps.folder'}
            folder = drive_service.files().create(body=folder_metadata, fields='id').execute()
            folder_id = folder.get('id')
        else:
            # Search for the existing folder
            results = drive_service.files().list(
                q=f"name='{target_folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false",
                fields="files(id, name)"
            ).execute()
            folders = results.get('files', [])
            if not folders:
                return f"Error: Folder '{target_folder_name}' not found. Please ask the user if they want to create it."
            folder_id = folders[0]['id']

        # 2. Download from Gmail
        attachment = gmail_service.users().messages().attachments().get(
            userId='me', messageId=message_id, id=attachment_id
        ).execute()
        
        import base64
        file_data = base64.urlsafe_b64decode(attachment['data'].encode('UTF-8'))

        # 3. Upload to Drive
        file_metadata = {'name': filename, 'parents': [folder_id]}
        media = MediaIoBaseUpload(io.BytesIO(file_data), mimetype='application/octet-stream', resumable=True)
        
        uploaded_file = drive_service.files().create(
            body=file_metadata, media_body=media, fields='id'
        ).execute()
        
        return f"Success! File '{filename}' saved to folder '{target_folder_name}'. Drive File ID: {uploaded_file.get('id')}"

    except Exception as e:
        return f"Failed to save attachment: {str(e)}"