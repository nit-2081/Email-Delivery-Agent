# Email Delivery Agent

A robust, feature-rich email automation system built in Python with template support, batch sending, delivery tracking, and scheduling capabilities.

![Email Agent](image/image.png)
## Features

- **SMTP Email Sending** - Send emails via any SMTP server (Gmail, Outlook, AWS SES, etc.)
- **Template Engine** - Jinja2-powered HTML/text templates with variable substitution
- **Batch Processing** - Send emails to multiple recipients from CSV files
- **Delivery Tracking** - Log and monitor all email delivery attempts
- **Scheduling** - Schedule emails to be sent at specific times
- **Attachments** - Support for multiple file attachments
- **CC/BCC Support** - Full support for carbon copy and blind carbon copy
- **CLI Interface** - Command-line tool for quick email operations
- **HTML & Plain Text** - Send both HTML and plain text versions

## Quick Start

### 1. Installation

```bash
# Clone or download the agent
cd email_agent

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a configuration file with your SMTP credentials:

```bash
python cli.py config \
  --username "your_email@gmail.com" \
  --password "your_app_password" \
  --server "smtp.gmail.com" \
  --port 587 \
  --from-name "My App" \
  -o config.json
```

Or manually create `config.json`:

```json
{
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 587,
  "username": "your_email@gmail.com",
  "password": "your_app_password",
  "use_tls": true,
  "from_name": "My Application",
  "from_email": "your_email@gmail.com"
}
```
or 

```
python cli.py config -u "your_email" -p "app_password" -o config.json
```

**Note:** For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833) instead of your regular password.

### 3. Send Your First Email

**Using Python:**

```python
from email_agent import EmailDeliveryAgent, EmailConfig, EmailMessage

# Load configuration
config = EmailDeliveryAgent.load_config("config.json")
agent = EmailDeliveryAgent(config)

# Create and send message
message = EmailMessage(
    to_email="recipient@example.com",
    subject="Hello from Email Agent",
    body="This is a test email!",
    html_body="<h1>Hello!</h1><p>This is a <b>test</b> email!</p>"
)

result = agent.send(message)
print(f"Status: {result.status}")
```

**Using CLI:**

```bash
python cli.py send \
  -c config.json \
  -t "recipient@example.com" \
  -s "Hello" \
  -b "Message body" \
  --html "<h1>Hello</h1>"
```

or 

```
python cli.py send -c config.json -t "user@example.com" -s "Hello" -b "Message"
```

## Usage Examples

### Send HTML Email with Template

```python
html_template = """
<html>
    <body>
        <h1>Hello {{ name }}!</h1>
        <p>Welcome to {{ company }}.</p>
        <p>Your username: {{ username }}</p>
    </body>
</html>
"""

message = EmailMessage(
    to_email="user@example.com",
    subject="Welcome {{ name }}",
    body="Welcome email",
    html_body=html_template,
    template_vars={
        "name": "John Doe",
        "company": "TechCorp",
        "username": "johndoe123"
    }
)

agent.send(message)
```

### Batch Send from CSV

Create a CSV file (`recipients.csv`):

```csv
email,name,company,username
john@example.com,John,TechCorp,john123
jane@example.com,Jane,Innovate,jane456
```

Send to all recipients:

```python
template = EmailMessage(
    subject="Hello {{ name }} from {{ company }}",
    body="Hi {{ name }}",
    html_body="<p>Hi <b>{{ name }}</b></p>"
)

results = agent.send_from_csv("recipients.csv", template)
```

Or via CLI:

```bash
python cli.py batch \
  -c config.json \
  --csv recipients.csv \
  --template template.json \
  --delay 2.0
```
or 

```
python cli.py batch -c config.json --csv recipients.csv --template template.json
```

### Send with Attachments

```python
message = EmailMessage(
    to_email="recipient@example.com",
    subject="Monthly Report",
    body="Please find the report attached.",
    attachments=["report.pdf", "data.xlsx"]
)

agent.send(message)
```

### Schedule Email

```python
from datetime import datetime, timedelta

message = EmailMessage(
    to_email="recipient@example.com",
    subject="Reminder",
    body="This is your scheduled reminder."
)

# Schedule for tomorrow at 9 AM
send_time = datetime.now() + timedelta(days=1)
send_time = send_time.replace(hour=9, minute=0)

agent.schedule_email(message, send_time)
agent.start_scheduler()  # Start background scheduler

# ... later ...
agent.stop_scheduler()
```

### Track Delivery

```python
# After sending emails
report = agent.get_delivery_report()

print(f"Total: {report['total']}")
print(f"Sent: {report['sent']}")
print(f"Failed: {report['failed']}")
print(f"Success Rate: {report['success_rate']:.1f}%")

# Export to JSON
agent.export_delivery_log("delivery_report.json")
```

## CLI Commands

### Send Single Email

```bash
python cli.py send \
  -c config.json \
  -t "recipient@example.com" \
  -s "Subject" \
  -b "Body text" \
  --html "<h1>HTML</h1>" \
  -a file.pdf \
  --cc "cc@example.com" \
  --bcc "bcc@example.com"
```

### Batch Send

```bash
python cli.py batch \
  -c config.json \
  --csv recipients.csv \
  --template template.json \
  --delay 1.5 \
  --email-column email
```

### Create Configuration

```bash
python cli.py config \
  --username "user@gmail.com" \
  --password "app_password" \
  --server "smtp.gmail.com" \
  --port 587 \
  --from-name "My App" \
  -o config.json
```

### Create Template

```bash
python cli.py template \
  --subject "Welcome {{ name }}" \
  --body "Hello {{ name }}" \
  --html welcome.html \
  -o template.json
```

## Template System

The agent uses Jinja2 for template rendering. Templates support:

- **Variables**: `{{ variable_name }}`
- **Conditionals**: `{% if condition %}...{% endif %}`
- **Loops**: `{% for item in items %}...{% endfor %}`
- **Filters**: `{{ name|upper }}`, `{{ price|round(2) }}`

### Example Template

```html
<!DOCTYPE html>
<html>
<body>
    <h1>Hello {{ name }}!</h1>
    
    {% if is_premium %}
        <p>Thank you for being a premium member!</p>
    {% else %}
        <p>Upgrade to premium for more features.</p>
    {% endif %}
    
    <ul>
    {% for feature in features %}
        <li>{{ feature }}</li>
    {% endfor %}
    </ul>
</body>
</html>
```

## SMTP Providers

### Gmail
```json
{
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 587,
  "username": "your_email@gmail.com",
  "password": "your_app_password"
}
```

### Outlook/Hotmail
```json
{
  "smtp_server": "smtp.office365.com",
  "smtp_port": 587,
  "username": "your_email@outlook.com",
  "password": "your_password"
}
```

### AWS SES
```json
{
  "smtp_server": "email-smtp.us-east-1.amazonaws.com",
  "smtp_port": 587,
  "username": "SES_ACCESS_KEY",
  "password": "SES_SECRET_KEY"
}
```

### SendGrid
```json
{
  "smtp_server": "smtp.sendgrid.net",
  "smtp_port": 587,
  "username": "apikey",
  "password": "YOUR_SENDGRID_API_KEY"
}
```

## Project Structure

```
email_agent/
├── email_agent.py      # Main agent class
├── cli.py              # Command-line interface
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── templates/         # Email templates
│   ├── welcome.html
│   └── notification.html
└── examples/          # Example files
    ├── config.json
    ├── recipients.csv
    ├── welcome_template.json
    └── example_usage.py
```

## API Reference

### EmailConfig

Configuration for SMTP server connection.

```python
EmailConfig(
    smtp_server: str,      # SMTP server hostname
    smtp_port: int,         # SMTP server port
    username: str,          # SMTP username
    password: str,          # SMTP password
    use_tls: bool = True,   # Use TLS encryption
    from_name: str = None,  # Display name
    from_email: str = None  # From email address
)
```

### EmailMessage

Email message structure.

```python
EmailMessage(
    to_email: str | List[str],    # Recipient(s)
    subject: str,                  # Email subject
    body: str,                     # Plain text body
    html_body: str = None,         # HTML body
    attachments: List[str] = None, # File paths
    cc: List[str] = None,          # CC recipients
    bcc: List[str] = None,         # BCC recipients
    template_vars: dict = None     # Template variables
)
```

### EmailDeliveryAgent

Main agent class.

| Method | Description |
|--------|-------------|
| `send(message)` | Send a single email |
| `send_batch(messages, delay)` | Send multiple emails |
| `send_from_csv(csv_path, template, ...)` | Batch send from CSV |
| `schedule_email(message, send_time)` | Schedule email |
| `start_scheduler()` | Start background scheduler |
| `stop_scheduler()` | Stop background scheduler |
| `get_delivery_report()` | Get delivery statistics |
| `export_delivery_log(filepath)` | Export log to JSON |
| `load_config(filepath)` | Load config from JSON |

## Error Handling

The agent handles common errors gracefully:

```python
result = agent.send(message)

if result.status == "sent":
    print(f"Success! Message ID: {result.message_id}")
elif result.status == "failed":
    print(f"Failed: {result.error_message}")
```

Common issues:
- **Authentication failed**: Check username/password
- **Connection refused**: Verify SMTP server and port
- **TLS required**: Ensure `use_tls=True` for port 587

## Best Practices

1. **Use App Passwords** - For Gmail and other providers that support it
2. **Rate Limiting** - Add delays between batch emails to avoid throttling
3. **Error Logging** - Always check delivery status and log failures
4. **Test First** - Send test emails before large batches
5. **Respect Privacy** - Use BCC for bulk emails to protect recipient privacy

## License

MIT License - Feel free to use in your projects.
