"""Gmail API client for email automation."""

import base64
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from datetime import datetime

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

import config


class GmailClient:
    """Client for interacting with Gmail API."""

    def __init__(self):
        self.service = None
        self.credentials = None

    def authenticate(self) -> bool:
        """Authenticate with Gmail API using OAuth2."""
        creds = None

        # Load existing token if available
        if config.TOKEN_PATH.exists():
            creds = Credentials.from_authorized_user_file(
                str(config.TOKEN_PATH), config.GMAIL_SCOPES
            )

        # If no valid credentials, initiate OAuth flow
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not config.CREDENTIALS_PATH.exists():
                    raise FileNotFoundError(
                        f"credentials.json not found at {config.CREDENTIALS_PATH}. "
                        "Download it from Google Cloud Console."
                    )

                flow = InstalledAppFlow.from_client_secrets_file(
                    str(config.CREDENTIALS_PATH), config.GMAIL_SCOPES
                )
                creds = flow.run_local_server(port=0)

            # Save credentials for next run
            config.TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(config.TOKEN_PATH, "w") as token:
                token.write(creds.to_json())

        self.credentials = creds
        self.service = build("gmail", "v1", credentials=creds)
        return True

    def get_emails_from_sender(
        self,
        sender: str,
        after_date: Optional[datetime] = None,
        max_results: int = 100,
    ) -> list[dict]:
        """
        Fetch emails from a specific sender.

        Args:
            sender: Email address of the sender to filter
            after_date: Only get emails after this date
            max_results: Maximum number of emails to retrieve

        Returns:
            List of email dictionaries with id, subject, body, date, etc.
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        # Build search query
        query = f"from:{sender}"
        if after_date:
            date_str = after_date.strftime("%Y/%m/%d")
            query += f" after:{date_str}"

        try:
            # Get list of message IDs
            results = (
                self.service.users()
                .messages()
                .list(userId="me", q=query, maxResults=max_results)
                .execute()
            )

            messages = results.get("messages", [])
            emails = []

            for msg in messages:
                email_data = self._get_email_details(msg["id"])
                if email_data:
                    emails.append(email_data)

            return emails

        except HttpError as error:
            print(f"Error fetching emails: {error}")
            return []

    def _get_email_details(self, message_id: str) -> Optional[dict]:
        """Get full details of an email by ID."""
        try:
            message = (
                self.service.users()
                .messages()
                .get(userId="me", id=message_id, format="full")
                .execute()
            )

            headers = message.get("payload", {}).get("headers", [])
            header_dict = {h["name"].lower(): h["value"] for h in headers}

            # Extract body content
            body = self._extract_body(message.get("payload", {}))

            return {
                "id": message_id,
                "thread_id": message.get("threadId"),
                "subject": header_dict.get("subject", "(No Subject)"),
                "from": header_dict.get("from", ""),
                "to": header_dict.get("to", ""),
                "date": header_dict.get("date", ""),
                "snippet": message.get("snippet", ""),
                "body": body,
                "labels": message.get("labelIds", []),
                "internal_date": message.get("internalDate"),
            }

        except HttpError as error:
            print(f"Error fetching email {message_id}: {error}")
            return None

    def _extract_body(self, payload: dict) -> str:
        """Extract email body from payload, handling multipart messages."""
        body = ""

        if "body" in payload and payload["body"].get("data"):
            body = base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8")
        elif "parts" in payload:
            for part in payload["parts"]:
                mime_type = part.get("mimeType", "")
                if mime_type == "text/plain":
                    if part.get("body", {}).get("data"):
                        body = base64.urlsafe_b64decode(
                            part["body"]["data"]
                        ).decode("utf-8")
                        break
                elif mime_type == "text/html" and not body:
                    if part.get("body", {}).get("data"):
                        body = base64.urlsafe_b64decode(
                            part["body"]["data"]
                        ).decode("utf-8")
                elif mime_type.startswith("multipart/"):
                    body = self._extract_body(part)
                    if body:
                        break

        return body

    def archive_email(self, message_id: str) -> bool:
        """
        Archive an email (remove from inbox but keep in All Mail).

        Args:
            message_id: The ID of the email to archive

        Returns:
            True if successful, False otherwise
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            self.service.users().messages().modify(
                userId="me",
                id=message_id,
                body={"removeLabelIds": ["INBOX"]},
            ).execute()
            return True

        except HttpError as error:
            print(f"Error archiving email {message_id}: {error}")
            return False

    def send_email(
        self,
        to: str,
        subject: str,
        body_html: str,
        body_text: Optional[str] = None,
    ) -> bool:
        """
        Send an email.

        Args:
            to: Recipient email address
            subject: Email subject
            body_html: HTML body content
            body_text: Plain text body (optional, for fallback)

        Returns:
            True if successful, False otherwise
        """
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            message = MIMEMultipart("alternative")
            message["to"] = to
            message["subject"] = subject

            # Add plain text version if provided
            if body_text:
                part1 = MIMEText(body_text, "plain")
                message.attach(part1)

            # Add HTML version
            part2 = MIMEText(body_html, "html")
            message.attach(part2)

            # Encode and send
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
            self.service.users().messages().send(
                userId="me", body={"raw": raw}
            ).execute()

            return True

        except HttpError as error:
            print(f"Error sending email: {error}")
            return False

    def get_user_email(self) -> str:
        """Get the authenticated user's email address."""
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            profile = self.service.users().getProfile(userId="me").execute()
            return profile.get("emailAddress", "")
        except HttpError:
            return ""
