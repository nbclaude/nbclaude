#!/usr/bin/env python3
"""
Email Automation for The Information Newsletter

This application:
1. Monitors Gmail for emails from hello@theinformation.com
2. Archives them immediately from inbox
3. Analyzes and stores the content
4. Sends a daily digest email with AI-powered summary
"""

import argparse
import time
from datetime import datetime
import schedule

import config
from gmail_client import GmailClient
from email_processor import EmailProcessor
from summarizer import EmailSummarizer


class EmailAutomation:
    """Main automation controller."""

    def __init__(self):
        self.gmail = GmailClient()
        self.processor = EmailProcessor()
        self.summarizer = EmailSummarizer()
        self._authenticated = False

    def authenticate(self):
        """Authenticate with Gmail."""
        print("Authenticating with Gmail...")
        self.gmail.authenticate()
        self._authenticated = True
        user_email = self.gmail.get_user_email()
        print(f"Authenticated as: {user_email}")

    def check_and_process_emails(self):
        """Check for new emails and process them."""
        if not self._authenticated:
            self.authenticate()

        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Checking for new emails from {config.TARGET_SENDER}...")

        # Fetch emails from target sender
        emails = self.gmail.get_emails_from_sender(config.TARGET_SENDER)

        new_count = 0
        for email in emails:
            email_id = email["id"]

            # Skip if already processed
            if self.processor.is_processed(email_id):
                continue

            print(f"  Processing: {email.get('subject', 'No Subject')[:60]}...")

            # Process the email
            processed = self.processor.process_email(email)

            # Store it
            self.processor.store_email(processed)

            # Archive from inbox
            if self.gmail.archive_email(email_id):
                print(f"    ✓ Archived from inbox")
            else:
                print(f"    ✗ Failed to archive")

            # Mark as processed
            self.processor.mark_processed(email_id)
            new_count += 1

        if new_count > 0:
            print(f"  Processed {new_count} new email(s)")
        else:
            print("  No new emails")

        return new_count

    def send_daily_digest(self):
        """Generate and send the daily digest email."""
        if not self._authenticated:
            self.authenticate()

        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Generating daily digest...")

        # Get undigested emails
        emails = self.processor.get_undigested_emails()

        if not emails:
            print("  No emails to digest")
            # Still send an empty digest so user knows the system is working
            digest_html = self.summarizer._generate_empty_digest()
        else:
            print(f"  Summarizing {len(emails)} email(s)...")
            digest_html = self.summarizer.generate_daily_digest(emails)

        # Send the digest
        recipient = config.DIGEST_RECIPIENT
        today = datetime.now().strftime("%B %d, %Y")
        subject = f"📰 The Information Digest - {today}"

        print(f"  Sending digest to {recipient}...")

        if self.gmail.send_email(recipient, subject, digest_html):
            print("  ✓ Digest sent successfully")

            # Mark emails as digested
            if emails:
                email_ids = [e["id"] for e in emails]
                self.processor.mark_as_digested(email_ids)
                print(f"  ✓ Marked {len(email_ids)} email(s) as digested")

            return True
        else:
            print("  ✗ Failed to send digest")
            return False

    def run_once(self):
        """Run a single check and optionally send digest."""
        self.check_and_process_emails()

    def run_digest_now(self):
        """Force send a digest immediately."""
        self.check_and_process_emails()
        self.send_daily_digest()

    def run_scheduled(self):
        """Run the automation on a schedule."""
        print("=" * 60)
        print("Email Automation for The Information")
        print("=" * 60)
        print(f"Target sender: {config.TARGET_SENDER}")
        print(f"Digest recipient: {config.DIGEST_RECIPIENT}")
        print(f"Check interval: Every {config.CHECK_INTERVAL_MINUTES} minutes")
        print(f"Digest time: {config.DIGEST_TIME}")
        print("=" * 60)

        # Authenticate on startup
        self.authenticate()

        # Run initial check
        self.check_and_process_emails()

        # Schedule email checks
        schedule.every(config.CHECK_INTERVAL_MINUTES).minutes.do(
            self.check_and_process_emails
        )

        # Schedule daily digest
        schedule.every().day.at(config.DIGEST_TIME).do(self.send_daily_digest)

        print(f"\nScheduler started. Press Ctrl+C to stop.")
        print(f"Next digest will be sent at {config.DIGEST_TIME}")

        try:
            while True:
                schedule.run_pending()
                time.sleep(30)  # Check every 30 seconds for pending tasks
        except KeyboardInterrupt:
            print("\n\nShutting down...")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Email automation for The Information newsletter"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Run a single email check without starting the scheduler",
    )
    parser.add_argument(
        "--digest",
        action="store_true",
        help="Send a digest immediately",
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate configuration without running",
    )

    args = parser.parse_args()

    if args.validate:
        try:
            config.validate_config()
            print("✓ Configuration is valid")
            return
        except ValueError as e:
            print(f"✗ {e}")
            return

    try:
        config.validate_config()
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("\nPlease check your .env file and credentials.json")
        return

    automation = EmailAutomation()

    if args.check:
        automation.run_once()
    elif args.digest:
        automation.run_digest_now()
    else:
        automation.run_scheduled()


if __name__ == "__main__":
    main()
