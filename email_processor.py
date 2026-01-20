"""Email processor for handling and storing emails from The Information."""

import json
import re
from datetime import datetime, date
from typing import Optional
from bs4 import BeautifulSoup
from dateutil import parser as date_parser

import config


class EmailProcessor:
    """Process and store emails for daily digest."""

    def __init__(self):
        self.emails_db = self._load_emails_db()
        self.processed_ids = self._load_processed_ids()

    def _load_emails_db(self) -> dict:
        """Load emails database from disk."""
        if config.EMAILS_DB_PATH.exists():
            with open(config.EMAILS_DB_PATH, "r") as f:
                return json.load(f)
        return {"emails": []}

    def _save_emails_db(self):
        """Save emails database to disk."""
        config.EMAILS_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(config.EMAILS_DB_PATH, "w") as f:
            json.dump(self.emails_db, f, indent=2, default=str)

    def _load_processed_ids(self) -> set:
        """Load set of already processed email IDs."""
        if config.PROCESSED_IDS_PATH.exists():
            with open(config.PROCESSED_IDS_PATH, "r") as f:
                return set(json.load(f))
        return set()

    def _save_processed_ids(self):
        """Save processed email IDs to disk."""
        config.PROCESSED_IDS_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(config.PROCESSED_IDS_PATH, "w") as f:
            json.dump(list(self.processed_ids), f)

    def is_processed(self, email_id: str) -> bool:
        """Check if an email has already been processed."""
        return email_id in self.processed_ids

    def mark_processed(self, email_id: str):
        """Mark an email as processed."""
        self.processed_ids.add(email_id)
        self._save_processed_ids()

    def process_email(self, email_data: dict) -> dict:
        """
        Process a raw email and extract relevant content.

        Args:
            email_data: Raw email data from Gmail API

        Returns:
            Processed email dictionary
        """
        # Parse the date
        email_date = None
        if email_data.get("date"):
            try:
                email_date = date_parser.parse(email_data["date"])
            except (ValueError, TypeError):
                pass

        if not email_date and email_data.get("internal_date"):
            try:
                timestamp = int(email_data["internal_date"]) / 1000
                email_date = datetime.fromtimestamp(timestamp)
            except (ValueError, TypeError):
                email_date = datetime.now()

        # Clean the body content
        body = email_data.get("body", "")
        clean_text = self._clean_html(body)

        # Extract article content if present
        articles = self._extract_articles(body, clean_text)

        processed = {
            "id": email_data["id"],
            "subject": email_data.get("subject", "(No Subject)"),
            "date": email_date.isoformat() if email_date else None,
            "date_str": email_date.strftime("%B %d, %Y at %I:%M %p") if email_date else "Unknown",
            "snippet": email_data.get("snippet", ""),
            "clean_text": clean_text,
            "articles": articles,
            "processed_at": datetime.now().isoformat(),
        }

        return processed

    def _clean_html(self, html_content: str) -> str:
        """Convert HTML to clean plain text."""
        if not html_content:
            return ""

        soup = BeautifulSoup(html_content, "lxml")

        # Remove script and style elements
        for element in soup(["script", "style", "head", "meta", "link"]):
            element.decompose()

        # Get text
        text = soup.get_text(separator="\n")

        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = "\n".join(chunk for chunk in chunks if chunk)

        # Remove excessive newlines
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def _extract_articles(self, html_content: str, clean_text: str) -> list[dict]:
        """
        Extract individual articles/stories from newsletter content.

        Args:
            html_content: Raw HTML content
            clean_text: Cleaned text content

        Returns:
            List of article dictionaries
        """
        articles = []

        if not html_content:
            return articles

        soup = BeautifulSoup(html_content, "lxml")

        # Try to find article sections - The Information typically has clear sections
        # Look for common patterns in newsletter structure

        # Pattern 1: Look for h2/h3 headers as article separators
        headers = soup.find_all(["h1", "h2", "h3"])
        for header in headers:
            title = header.get_text(strip=True)
            if title and len(title) > 10:  # Skip very short headers
                # Get content until next header
                content_parts = []
                for sibling in header.find_next_siblings():
                    if sibling.name in ["h1", "h2", "h3"]:
                        break
                    text = sibling.get_text(strip=True)
                    if text:
                        content_parts.append(text)

                if content_parts:
                    articles.append({
                        "title": title,
                        "content": " ".join(content_parts)[:2000],  # Limit length
                    })

        # If no articles found via headers, treat the whole email as one article
        if not articles and clean_text:
            # Try to extract a title from the subject or first line
            lines = clean_text.split("\n")
            title = lines[0][:100] if lines else "Newsletter Update"
            content = clean_text[:3000]

            articles.append({
                "title": title,
                "content": content,
            })

        return articles

    def store_email(self, processed_email: dict):
        """Store a processed email in the database."""
        # Check if already stored
        existing_ids = {e["id"] for e in self.emails_db["emails"]}
        if processed_email["id"] not in existing_ids:
            self.emails_db["emails"].append(processed_email)
            self._save_emails_db()

    def get_todays_emails(self) -> list[dict]:
        """Get all emails from today."""
        today = date.today().isoformat()
        return [
            email for email in self.emails_db["emails"]
            if email.get("date", "").startswith(today)
        ]

    def get_emails_for_date(self, target_date: date) -> list[dict]:
        """Get all emails for a specific date."""
        date_str = target_date.isoformat()
        return [
            email for email in self.emails_db["emails"]
            if email.get("date", "").startswith(date_str)
        ]

    def get_undigested_emails(self) -> list[dict]:
        """Get emails that haven't been included in a digest yet."""
        return [
            email for email in self.emails_db["emails"]
            if not email.get("digested", False)
        ]

    def mark_as_digested(self, email_ids: list[str]):
        """Mark emails as included in a digest."""
        for email in self.emails_db["emails"]:
            if email["id"] in email_ids:
                email["digested"] = True
        self._save_emails_db()

    def clear_old_emails(self, days_to_keep: int = 30):
        """Remove emails older than specified days."""
        from datetime import timedelta

        cutoff = datetime.now() - timedelta(days=days_to_keep)
        cutoff_str = cutoff.isoformat()

        self.emails_db["emails"] = [
            email for email in self.emails_db["emails"]
            if email.get("date", "") >= cutoff_str or not email.get("digested", False)
        ]
        self._save_emails_db()
