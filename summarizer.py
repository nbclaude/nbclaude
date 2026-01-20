"""AI-powered email summarization using Claude API."""

import anthropic

import config


class EmailSummarizer:
    """Summarize and analyze emails using Claude."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        self.model = "claude-sonnet-4-20250514"

    def summarize_email(self, email: dict) -> dict:
        """
        Generate a summary and analysis of a single email.

        Args:
            email: Processed email dictionary

        Returns:
            Dictionary with summary and key points
        """
        content = self._prepare_email_content(email)

        prompt = f"""Analyze this newsletter email from The Information and provide:

1. **Summary** (2-3 sentences): A concise overview of the main content
2. **Key Points** (bullet points): The most important takeaways
3. **Notable Companies/People**: Any significant mentions
4. **Market Implications**: Brief analysis of what this means for the tech industry

Email Content:
---
Subject: {email.get('subject', 'No Subject')}
Date: {email.get('date_str', 'Unknown')}

{content}
---

Provide your analysis in a clear, structured format."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                messages=[{"role": "user", "content": prompt}],
            )

            analysis = response.content[0].text

            return {
                "email_id": email["id"],
                "subject": email.get("subject"),
                "analysis": analysis,
                "success": True,
            }

        except Exception as e:
            return {
                "email_id": email["id"],
                "subject": email.get("subject"),
                "analysis": f"Error generating analysis: {str(e)}",
                "success": False,
            }

    def generate_daily_digest(self, emails: list[dict]) -> str:
        """
        Generate a comprehensive daily digest of all emails.

        Args:
            emails: List of processed email dictionaries

        Returns:
            HTML content for the daily digest email
        """
        if not emails:
            return self._generate_empty_digest()

        # Prepare content from all emails
        all_content = []
        for email in emails:
            content = self._prepare_email_content(email)
            all_content.append(f"""
### {email.get('subject', 'No Subject')}
**Received:** {email.get('date_str', 'Unknown')}

{content[:2000]}
---""")

        combined_content = "\n".join(all_content)

        prompt = f"""You are creating a daily digest email summarizing all newsletters received today from The Information.

Create a well-organized digest with the following sections:

1. **Executive Summary** (3-4 sentences): High-level overview of today's key news
2. **Top Stories**: The most important stories, each with:
   - Headline
   - 2-3 sentence summary
   - Why it matters
3. **Quick Hits**: Brief mentions of other notable items
4. **Companies & People to Watch**: Key mentions worth tracking
5. **Market Outlook**: Overall implications for tech/business

Today's Newsletters ({len(emails)} total):
{combined_content}

Format your response as clean HTML that can be sent in an email. Use proper HTML tags for structure (h2, h3, p, ul, li, strong, etc.). Make it visually scannable and easy to read. Do not include <html>, <head>, or <body> tags - just the content."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=3000,
                messages=[{"role": "user", "content": prompt}],
            )

            html_content = response.content[0].text
            return self._wrap_digest_html(html_content, len(emails))

        except Exception as e:
            return self._generate_error_digest(str(e), emails)

    def _prepare_email_content(self, email: dict) -> str:
        """Prepare email content for analysis."""
        parts = []

        # Add snippet if available
        if email.get("snippet"):
            parts.append(email["snippet"])

        # Add article content if available
        if email.get("articles"):
            for article in email["articles"]:
                parts.append(f"**{article.get('title', '')}**")
                parts.append(article.get("content", ""))

        # Fall back to clean text
        if not parts and email.get("clean_text"):
            parts.append(email["clean_text"][:3000])

        return "\n\n".join(parts)

    def _wrap_digest_html(self, content: str, email_count: int) -> str:
        """Wrap the digest content in a styled HTML template."""
        from datetime import datetime

        today = datetime.now().strftime("%A, %B %d, %Y")

        return f"""
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; max-width: 700px; margin: 0 auto; padding: 20px; color: #333;">
    <div style="border-bottom: 3px solid #1a73e8; padding-bottom: 15px; margin-bottom: 25px;">
        <h1 style="margin: 0; color: #1a73e8; font-size: 24px;">📰 The Information Daily Digest</h1>
        <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">{today} • {email_count} newsletter{"s" if email_count != 1 else ""} summarized</p>
    </div>

    <div style="line-height: 1.6;">
        {content}
    </div>

    <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #e0e0e0; font-size: 12px; color: #888;">
        <p>This digest was automatically generated by your email automation system.</p>
        <p>Original emails have been archived from your inbox.</p>
    </div>
</div>
"""

    def _generate_empty_digest(self) -> str:
        """Generate a digest when no emails were received."""
        from datetime import datetime

        today = datetime.now().strftime("%A, %B %d, %Y")

        return f"""
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; max-width: 700px; margin: 0 auto; padding: 20px; color: #333;">
    <div style="border-bottom: 3px solid #1a73e8; padding-bottom: 15px; margin-bottom: 25px;">
        <h1 style="margin: 0; color: #1a73e8; font-size: 24px;">📰 The Information Daily Digest</h1>
        <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">{today}</p>
    </div>

    <div style="padding: 30px; background: #f5f5f5; border-radius: 8px; text-align: center;">
        <p style="font-size: 16px; color: #666;">No newsletters from The Information were received today.</p>
        <p style="font-size: 14px; color: #888;">Check back tomorrow for your next digest.</p>
    </div>
</div>
"""

    def _generate_error_digest(self, error: str, emails: list[dict]) -> str:
        """Generate a fallback digest when AI summarization fails."""
        from datetime import datetime

        today = datetime.now().strftime("%A, %B %d, %Y")

        email_list = ""
        for email in emails:
            email_list += f"""
            <li style="margin-bottom: 10px;">
                <strong>{email.get('subject', 'No Subject')}</strong><br>
                <span style="color: #666; font-size: 14px;">{email.get('date_str', 'Unknown')}</span><br>
                <p style="margin: 5px 0; color: #444;">{email.get('snippet', '')}</p>
            </li>"""

        return f"""
<div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; max-width: 700px; margin: 0 auto; padding: 20px; color: #333;">
    <div style="border-bottom: 3px solid #1a73e8; padding-bottom: 15px; margin-bottom: 25px;">
        <h1 style="margin: 0; color: #1a73e8; font-size: 24px;">📰 The Information Daily Digest</h1>
        <p style="margin: 5px 0 0 0; color: #666; font-size: 14px;">{today} • {len(emails)} newsletter{"s" if len(emails) != 1 else ""}</p>
    </div>

    <div style="padding: 15px; background: #fff3cd; border-radius: 8px; margin-bottom: 20px;">
        <p style="margin: 0; color: #856404;"><strong>Note:</strong> AI summarization encountered an error. Here's a list of today's newsletters:</p>
    </div>

    <ul style="list-style: none; padding: 0;">
        {email_list}
    </ul>

    <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #e0e0e0; font-size: 12px; color: #888;">
        <p>Error details: {error}</p>
    </div>
</div>
"""
