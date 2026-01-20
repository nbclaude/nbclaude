# Email Automation for The Information

Automatically process newsletters from The Information, archive them from your inbox, and receive a daily AI-powered digest.

## Features

- **Automatic Inbox Cleanup**: Emails from `hello@theinformation.com` are immediately archived
- **AI-Powered Analysis**: Uses Claude to summarize and analyze newsletter content
- **Daily Digest**: Receive a comprehensive summary email at your preferred time
- **Persistent Storage**: Emails are stored locally for historical reference

## Setup

### 1. Prerequisites

- Python 3.10+
- Gmail account
- Google Cloud Console access
- Anthropic API key

### 2. Gmail API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable the Gmail API
4. Configure OAuth consent screen (External, add your email as test user)
5. Create OAuth 2.0 credentials (Desktop application)
6. Download the credentials and save as `credentials.json` in project root

### 3. Installation

```bash
# Clone the repository
git clone <repo-url>
cd nbclaude

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Configuration

Create a `.env` file based on the example:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```env
ANTHROPIC_API_KEY=your_anthropic_api_key
DIGEST_RECIPIENT=your_email@gmail.com
DIGEST_TIME=18:00
CHECK_INTERVAL_MINUTES=5
TIMEZONE=America/Los_Angeles
```

### 5. First Run (Authentication)

Run the script to authenticate with Gmail:

```bash
python main.py --check
```

This will open a browser window for OAuth authentication. After authenticating, a token will be saved for future runs.

## Usage

### Run Continuously (Recommended)

```bash
python main.py
```

This starts the scheduler that:
- Checks for new emails every 5 minutes (configurable)
- Sends a daily digest at the configured time

### One-time Check

```bash
python main.py --check
```

Checks for new emails and processes them without sending a digest.

### Send Digest Now

```bash
python main.py --digest
```

Immediately processes any pending emails and sends a digest.

### Validate Configuration

```bash
python main.py --validate
```

Checks that all required configuration is in place.

## Running as a Background Service

### Using systemd (Linux)

Create `/etc/systemd/system/email-automation.service`:

```ini
[Unit]
Description=Email Automation Service
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/nbclaude
ExecStart=/path/to/nbclaude/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Then:

```bash
sudo systemctl enable email-automation
sudo systemctl start email-automation
```

### Using Docker

A Dockerfile can be added for containerized deployment.

## File Structure

```
nbclaude/
├── main.py              # Main entry point
├── gmail_client.py      # Gmail API wrapper
├── email_processor.py   # Email processing and storage
├── summarizer.py        # AI summarization with Claude
├── config.py            # Configuration management
├── requirements.txt     # Python dependencies
├── credentials.json     # Gmail OAuth credentials (you provide)
├── .env                 # Environment variables (you create)
└── data/                # Auto-created data directory
    ├── token.json       # Gmail auth token
    ├── emails.json      # Processed emails database
    └── processed_ids.json  # Track processed email IDs
```

## Customization

### Change Target Sender

Edit `.env`:

```env
TARGET_SENDER=different@sender.com
```

### Adjust Digest Timing

Edit `.env`:

```env
DIGEST_TIME=09:00  # Morning digest
CHECK_INTERVAL_MINUTES=10  # Check less frequently
```

## Troubleshooting

### "credentials.json not found"

Download OAuth credentials from Google Cloud Console and save as `credentials.json`.

### "ANTHROPIC_API_KEY is not set"

Add your Anthropic API key to the `.env` file.

### Gmail authentication fails

1. Ensure your email is added as a test user in Google Cloud Console
2. Delete `data/token.json` and re-authenticate
3. Check that Gmail API is enabled in your project

## License

MIT
