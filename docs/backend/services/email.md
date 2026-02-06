# Email Service

The email service handles sending research reports via SMTP. It supports both plain text and file attachments.

## Overview

The email service provides a simple interface for sending emails with attachments, primarily used to deliver generated reports to users.

## Configuration

### Required Environment Variables

```bash
# SMTP Server Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@cognitiva.com
```

### Provider-Specific Setup

=== "Gmail"
**Requirements:** - Enable 2-factor authentication - Generate app-specific password - Use `smtp.gmail.com:587`

    **Steps:**
    1. Go to Google Account settings
    2. Security → 2-Step Verification
    3. App passwords → Generate new
    4. Use generated password for `SMTP_PASSWORD`

    **Configuration:**
    ```bash
    SMTP_HOST=smtp.gmail.com
    SMTP_PORT=587
    SMTP_USERNAME=your-email@gmail.com
    SMTP_PASSWORD=xxxx-xxxx-xxxx-xxxx
    SMTP_FROM=your-email@gmail.com
    ```

=== "Outlook/Office 365"
**Configuration:**
`bash
    SMTP_HOST=smtp.office365.com
    SMTP_PORT=587
    SMTP_USERNAME=your-email@outlook.com
    SMTP_PASSWORD=your-password
    SMTP_FROM=your-email@outlook.com
    `

=== "SendGrid"
**Configuration:**
`bash
    SMTP_HOST=smtp.sendgrid.net
    SMTP_PORT=587
    SMTP_USERNAME=apikey
    SMTP_PASSWORD=your-sendgrid-api-key
    SMTP_FROM=verified-sender@yourdomain.com
    `

=== "AWS SES"
**Configuration:**
`bash
    SMTP_HOST=email-smtp.us-east-1.amazonaws.com
    SMTP_PORT=587
    SMTP_USERNAME=your-smtp-username
    SMTP_PASSWORD=your-smtp-password
    SMTP_FROM=verified@yourdomain.com
    `

## Usage

### Function Signature

```python
def send_email(
    recipient: str,
    subject: str,
    body: str,
    attachment_path: Optional[str] = None
) -> None:
    """
    Send an email via SMTP.

    Args:
        recipient: Email address to send to
        subject: Email subject line
        body: Plain text body content
        attachment_path: Optional file path to attach

    Raises:
        ValueError: If SMTP configuration is incomplete
        Exception: If email sending fails
    """
```

### Basic Example

```python
from cognitiva.services.email_service import send_email

send_email(
    recipient="user@example.com",
    subject="Research Report Ready",
    body="Your requested research report is attached.",
    attachment_path="/path/to/report.pdf"
)
```

### From API Endpoint

The `/publish` endpoint can automatically send emails:

```bash
curl -X POST http://localhost:8000/publish \
  -H "Content-Type: application/json" \
  -d '{
    "title": "My Report",
    "content": "# Report\n\nContent...",
    "format": "pdf",
    "email": "recipient@example.com",
    "email_subject": "Your Report is Ready",
    "email_body": "Please find your report attached."
  }'
```

### From LangGraph Workflow

The publish node can trigger email delivery:

```python
context = {
    "publish": True,
    "output_format": "pdf",
    "email": "user@example.com",
    "email_subject": "Research Complete",
    "email_body": "Your research on GraphQL is attached."
}

result = await handle_message("Explain GraphQL", context)
```

## Implementation Details

### Email Construction

```python
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

def send_email(recipient, subject, body, attachment_path=None):
    # Validate configuration
    if not all([SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD]):
        raise ValueError("SMTP configuration incomplete")

    # Create message
    msg = MIMEMultipart()
    msg["From"] = SMTP_FROM
    msg["To"] = recipient
    msg["Subject"] = subject

    # Add body
    msg.attach(MIMEText(body, "plain"))

    # Add attachment if provided
    if attachment_path:
        with open(attachment_path, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())

        encoders.encode_base64(part)
        filename = os.path.basename(attachment_path)
        part.add_header(
            "Content-Disposition",
            f"attachment; filename={filename}"
        )
        msg.attach(part)

    # Send via SMTP
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        server.send_message(msg)
```

### Error Handling

**Configuration Validation:**

```python
# Check required variables
required = ["SMTP_HOST", "SMTP_USERNAME", "SMTP_PASSWORD"]
missing = [var for var in required if not os.getenv(var)]

if missing:
    raise ValueError(f"Missing SMTP config: {', '.join(missing)}")
```

**Connection Errors:**

```python
try:
    server.starttls()
    server.login(SMTP_USERNAME, SMTP_PASSWORD)
except smtplib.SMTPAuthenticationError:
    raise Exception("SMTP authentication failed. Check credentials.")
except smtplib.SMTPException as e:
    raise Exception(f"SMTP error: {str(e)}")
```

**Attachment Errors:**

```python
if attachment_path and not os.path.exists(attachment_path):
    raise FileNotFoundError(f"Attachment not found: {attachment_path}")
```

## Security Best Practices

### Credentials Management

❌ **Don't:**

```python
# Hardcoded credentials (NEVER DO THIS)
SMTP_PASSWORD = "my-password-123"
```

✅ **Do:**

```python
# Environment variables
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
```

### App-Specific Passwords

- Use app-specific passwords instead of account passwords
- Rotate credentials regularly
- Revoke unused app passwords

### TLS/SSL

```python
# Always use TLS
server.starttls()

# Or use SSL directly
server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
```

### Sender Verification

- Use verified sender addresses
- Configure SPF/DKIM/DMARC records
- Avoid generic from addresses

## Testing

### Manual Testing

```python
# Test basic email
send_email(
    recipient="test@example.com",
    subject="Test Email",
    body="This is a test message from Cognitiva."
)

# Test with attachment
send_email(
    recipient="test@example.com",
    subject="Test with Attachment",
    body="Please find the test document attached.",
    attachment_path="/path/to/test.pdf"
)
```

### Unit Testing

```python
from unittest.mock import patch, MagicMock

def test_send_email_success(mocker):
    # Given: Mock SMTP server
    mock_smtp = MagicMock()
    mocker.patch("smtplib.SMTP", return_value=mock_smtp)

    # When: Send email
    send_email(
        recipient="test@example.com",
        subject="Test",
        body="Test body"
    )

    # Then: SMTP methods called correctly
    mock_smtp.__enter__().starttls.assert_called_once()
    mock_smtp.__enter__().login.assert_called_once()
    mock_smtp.__enter__().send_message.assert_called_once()
```

### Integration Testing

```bash
# Use a test SMTP service like Mailtrap
SMTP_HOST=smtp.mailtrap.io
SMTP_PORT=587
SMTP_USERNAME=your-mailtrap-username
SMTP_PASSWORD=your-mailtrap-password
SMTP_FROM=test@cognitiva.com
```

## Troubleshooting

### Common Issues

=== "Authentication Failed"
**Error:**
`     SMTPAuthenticationError: (535, b'5.7.8 Username and Password not accepted')
    `

    **Solutions:**
    - Verify credentials are correct
    - Enable "Less secure app access" (Gmail)
    - Use app-specific password
    - Check SMTP host and port

=== "Connection Timeout"
**Error:**
`     TimeoutError: [Errno 110] Connection timed out
    `

    **Solutions:**
    - Check firewall settings
    - Verify SMTP_HOST and SMTP_PORT
    - Ensure internet connectivity
    - Try alternative port (465 for SSL)

=== "Sender Rejected"
**Error:**
`     SMTPSenderRefused: (553, b'5.7.1 Sender address rejected')
    `

    **Solutions:**
    - Use verified sender address
    - Match SMTP_FROM with SMTP_USERNAME
    - Configure domain authentication

=== "Attachment Too Large"
**Error:**
`     SMTPDataError: (552, b'5.3.4 Message size exceeds limit')
    `

    **Solutions:**
    - Reduce attachment size
    - Compress files before sending
    - Use cloud storage links instead
    - Check provider's size limits

### Debug Mode

```python
import logging

# Enable SMTP debugging
logging.basicConfig(level=logging.DEBUG)

# Or set debug level on SMTP
server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
server.set_debuglevel(1)  # Print SMTP conversation
```

## Rate Limiting

### Provider Limits

| Provider | Daily Limit      | Rate Limit |
| -------- | ---------------- | ---------- |
| Gmail    | 500/day          | 20/minute  |
| Outlook  | 300/day          | 30/minute  |
| SendGrid | Varies by plan   | Varies     |
| AWS SES  | Varies by region | 14/second  |

### Implementation

```python
from time import sleep

def rate_limited_send(recipients, subject, body):
    for i, recipient in enumerate(recipients):
        send_email(recipient, subject, body)

        # Wait to avoid rate limits
        if (i + 1) % 20 == 0:
            sleep(60)  # Wait 1 minute every 20 emails
```

## Monitoring

### Logging

```python
import logging

logger = logging.getLogger(__name__)

def send_email(recipient, subject, body, attachment_path=None):
    try:
        # ... send logic ...
        logger.info(f"Email sent successfully to {recipient}")
    except Exception as e:
        logger.error(f"Failed to send email to {recipient}: {str(e)}")
        raise
```

### Metrics

Track:

- Total emails sent
- Failures by error type
- Average send time
- Attachment sizes

## Alternative Approaches

### Email APIs

For production, consider using email APIs instead of SMTP:

=== "SendGrid API"

````python
import sendgrid
from sendgrid.helpers.mail import Mail

    sg = sendgrid.SendGridAPIClient(api_key=SENDGRID_API_KEY)

    message = Mail(
        from_email='from@example.com',
        to_emails='to@example.com',
        subject='Test',
        html_content='<strong>Test</strong>'
    )

    response = sg.send(message)
    ```

=== "AWS SES API"
```python
import boto3

    ses = boto3.client('ses', region_name='us-east-1')

    response = ses.send_email(
        Source='sender@example.com',
        Destination={'ToAddresses': ['recipient@example.com']},
        Message={
            'Subject': {'Data': 'Test'},
            'Body': {'Text': {'Data': 'Test body'}}
        }
    )
    ```

### Benefits of APIs over SMTP

- Better rate limits
- Detailed analytics
- Bounce/complaint handling
- Template management
- Webhook support

## Next Steps

- [Publish Service](publish.md) - Generate files for email attachments
- [API Reference](../api.md) - Email endpoint documentation
- [Testing Guide](../testing.md) - Test email functionality
````
