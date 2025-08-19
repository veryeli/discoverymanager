"""Utilities for emailing us"""

import os
import pickle
import base64

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import make_msgid

from google.auth.exceptions import RefreshError
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config import (
    SCOPES,
    CREDENTIALS_FILE,
    TOKEN_FILE,
    GMAIL_USER,
)

def get_gmail_service():
    """get the gmail service"""
    # creds = gmail_authenticate()
    try:
        creds = pickle.load(open(TOKEN_FILE, 'rb'))
    except RefreshError:
        creds = gmail_authenticate()
    service = build('gmail', 'v1', credentials=creds)
    return service


def gmail_authenticate():
    """if we need better credentials, get them"""
    # Variable creds will store the user access token.
    # If no valid token found, we will create one.
    creds = None
    if os.path.exists(TOKEN_FILE):
        # creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        creds = pickle.load(open(TOKEN_FILE, 'rb'))

    # If credentials are not available or are invalid, ask the user to log in.
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
        creds = flow.run_local_server(port=0)

        # Save the access token in token.pickle file for the next run
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)
    return creds


def compose_reply(original_message, reply_body):
    """Compose a reply to the original message."""
    headers = original_message['payload']['headers']
    subject = next(header['value'] for header in headers if header['name'] == 'Subject')

    original_msg_id = next(
        (h['value'] for h in headers if h['name'].lower() == 'message-id'),
        None
    )

    reply = MIMEMultipart('alternative')
    reply['To'] = 'discovery@ndsdetroit.org'
    reply['Subject'] = f"Re: {subject}"
    reply['From'] = GMAIL_USER

    if original_msg_id:
        reply['In-Reply-To'] = original_msg_id
        reply['References'] = original_msg_id

    # New Message-ID
    reply['Message-ID'] = make_msgid()

    reply.attach(MIMEText(reply_body, 'plain'))

    # Return both the MIME reply and the threadId separately
    return reply, original_message.get('threadId')


def send_gmail_reply(original_message, reply_body):
    service = get_gmail_service()

    reply, thread_id = compose_reply(original_message, reply_body)
    raw_message = base64.urlsafe_b64encode(reply.as_bytes()).decode()

    message = {'raw': raw_message}
    if thread_id:
        message['threadId'] = thread_id

    try:
        sent_message = service.users().messages().send(userId="me", body=message).execute()
        print(f"Replied to {original_message['id']}, sent {sent_message['id']}")
    except Exception as e:
        print("------OH NO ----")
        print(f"Failed to send reply: {e}")
