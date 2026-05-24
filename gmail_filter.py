#!/usr/bin/env python3
"""Create a Gmail filter that auto-deletes emails from a specific sender."""

import os
import sys

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ["https://www.googleapis.com/auth/gmail.settings.basic"]
TOKEN_FILE = "token.json"
CREDENTIALS_FILE = "credentials.json"

# Sender whose emails will be automatically moved to Trash
SENDER_TO_DELETE = "helene.casenave@gmail.com"


def get_service():
    creds = None
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                print(f"ERROR: '{CREDENTIALS_FILE}' not found.\n")
                print("Setup steps:")
                print("  1. Visit https://console.cloud.google.com/")
                print("  2. Create (or select) a project and enable the Gmail API")
                print("  3. Go to APIs & Services > Credentials")
                print("  4. Create OAuth 2.0 credentials  →  Desktop app")
                print(f"  5. Download the JSON file and save it as '{CREDENTIALS_FILE}'")
                print("     in the same directory as this script, then re-run.")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as fh:
            fh.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


def create_delete_filter(service, sender_email: str) -> dict:
    filter_body = {
        "criteria": {"from": sender_email},
        "action": {
            # Move to Trash and remove from Inbox — equivalent to Gmail's "Delete it" action
            "addLabelIds": ["TRASH"],
            "removeLabelIds": ["INBOX"],
        },
    }
    return (
        service.users()
        .settings()
        .filters()
        .create(userId="me", body=filter_body)
        .execute()
    )


def main():
    print("Connecting to Gmail...")
    service = get_service()

    print(f"Creating filter: auto-delete all mail from {SENDER_TO_DELETE}")
    try:
        result = create_delete_filter(service, SENDER_TO_DELETE)
        print(f"Done. Filter ID: {result['id']}")
        print("All future emails from this sender will be moved to Trash automatically.")
    except HttpError as exc:
        print(f"Gmail API error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
