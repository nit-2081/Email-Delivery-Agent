from email_agent import EmailDeliveryAgent, EmailMessage
from datetime import datetime

config = EmailDeliveryAgent.load_config("config.json")
agent = EmailDeliveryAgent(config)

# Read notification template
with open("templates/notification.html", "r") as f:
    html_template = f.read()

message = EmailMessage(
    to_email="niteshrajbanshi78@gmail.com",
    subject="System Notification",
    body="System notification",
    html_body=html_template,
    template_vars={
        "title": "Important Update",
        "alert_type": "success",
        "headline": "Your account has been verified",
        "message": "Your email address has been successfully verified and your account is now fully active.",
        "details": "Verification completed at " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "action_url": "https://example.com/dashboard",
        "action_text": "Go to Dashboard",
        "system_name": "TechCorp System",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
)

agent.send(message)