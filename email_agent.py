#!/usr/bin/env python3
"""
Email Delivery Agent
A robust email automation system with template support, batch sending, and delivery tracking.
"""

import smtplib
import ssl
import json
import logging
import csv
import schedule
import time
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from typing import List, Dict, Optional, Union
from dataclasses import dataclass, asdict
from jinja2 import Template
import threading


@dataclass
class EmailConfig:
    """Email server configuration"""
    smtp_server: str
    smtp_port: int
    username: str
    password: str
    use_tls: bool = True
    from_name: Optional[str] = None
    from_email: Optional[str] = None


@dataclass
class EmailMessage:
    """Email message structure"""
    to_email: Union[str, List[str]]
    subject: str
    body: str
    html_body: Optional[str] = None
    attachments: Optional[List[str]] = None
    cc: Optional[List[str]] = None
    bcc: Optional[List[str]] = None
    template_vars: Optional[Dict] = None


@dataclass
class DeliveryRecord:
    """Track email delivery status"""
    message_id: str
    to_email: str
    subject: str
    sent_at: datetime
    status: str  # 'sent', 'failed', 'pending'
    error_message: Optional[str] = None


class EmailDeliveryAgent:
    """
    Main email delivery agent class.
    Handles SMTP connections, template rendering, batch sending, and delivery tracking.
    """
    
    def __init__(self, config: EmailConfig, log_file: str = "email_delivery.log"):
        self.config = config
        self.delivery_log: List[DeliveryRecord] = []
        self.templates_dir = Path("templates")
        self.templates_dir.mkdir(exist_ok=True)
        self._setup_logging(log_file)
        self.scheduled_jobs = []
        self._scheduler_thread = None
        self._running = False
        
    def _setup_logging(self, log_file: str):
        """Configure logging for delivery tracking"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def _get_smtp_connection(self) -> smtplib.SMTP:
        """Establish SMTP connection"""
        context = ssl.create_default_context() if self.config.use_tls else None
        server = smtplib.SMTP(self.config.smtp_server, self.config.smtp_port)
        
        if self.config.use_tls:
            server.starttls(context=context)
            
        server.login(self.config.username, self.config.password)
        return server
    
    def load_template(self, template_name: str) -> Template:
        """Load a Jinja2 email template"""
        template_path = self.templates_dir / f"{template_name}.html"
        if not template_path.exists():
            template_path = self.templates_dir / f"{template_name}.txt"
            
        with open(template_path, 'r', encoding='utf-8') as f:
            return Template(f.read())
    
    def render_template(self, template_name: str, variables: Dict) -> str:
        """Render a template with variables"""
        template = self.load_template(template_name)
        return template.render(**variables)
    
    def create_message(self, msg: EmailMessage) -> MIMEMultipart:
        """Create MIME message from EmailMessage"""
        message = MIMEMultipart("alternative")
        message["Subject"] = msg.subject
        
        # Set from address
        from_email = self.config.from_email or self.config.username
        from_name = self.config.from_name or from_email
        message["From"] = f"{from_name} <{from_email}>"
        
        # Handle recipients
        if isinstance(msg.to_email, list):
            message["To"] = ", ".join(msg.to_email)
        else:
            message["To"] = msg.to_email
            
        if msg.cc:
            message["Cc"] = ", ".join(msg.cc)
            
        if msg.bcc:
            message["Bcc"] = ", ".join(msg.bcc)
        
        # Attach plain text body
        message.attach(MIMEText(msg.body, "plain"))
        
        # Attach HTML body if provided
        if msg.html_body:
            message.attach(MIMEText(msg.html_body, "html"))
        
        # Handle attachments
        if msg.attachments:
            for filepath in msg.attachments:
                self._attach_file(message, filepath)
                
        return message
    
    def _attach_file(self, message: MIMEMultipart, filepath: str):
        """Attach a file to the message"""
        with open(filepath, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
            
        encoders.encode_base64(part)
        filename = Path(filepath).name
        part.add_header(
            "Content-Disposition",
            f"attachment; filename= {filename}",
        )
        message.attach(part)
    
    def send(self, message: EmailMessage) -> DeliveryRecord:
        """Send a single email"""
        msg_id = f"{datetime.now().timestamp()}"
        
        try:
            # Render template if template_vars provided
            if message.template_vars and message.html_body:
                template = Template(message.html_body)
                message.html_body = template.render(**message.template_vars)
            if message.template_vars:
                template = Template(message.body)
                message.body = template.render(**message.template_vars)
            
            # Create and send message
            mime_msg = self.create_message(message)
            
            with self._get_smtp_connection() as server:
                recipients = self._get_all_recipients(message)
                server.sendmail(
                    self.config.from_email or self.config.username,
                    recipients,
                    mime_msg.as_string()
                )
            
            # Log success
            record = DeliveryRecord(
                message_id=msg_id,
                to_email=str(message.to_email),
                subject=message.subject,
                sent_at=datetime.now(),
                status="sent"
            )
            self.delivery_log.append(record)
            self.logger.info(f"Email sent successfully to {message.to_email}")
            return record
            
        except Exception as e:
            # Log failure
            record = DeliveryRecord(
                message_id=msg_id,
                to_email=str(message.to_email),
                subject=message.subject,
                sent_at=datetime.now(),
                status="failed",
                error_message=str(e)
            )
            self.delivery_log.append(record)
            self.logger.error(f"Failed to send email to {message.to_email}: {e}")
            return record
    
    def _get_all_recipients(self, msg: EmailMessage) -> List[str]:
        """Get all recipient addresses"""
        recipients = []
        
        if isinstance(msg.to_email, list):
            recipients.extend(msg.to_email)
        else:
            recipients.append(msg.to_email)
            
        if msg.cc:
            recipients.extend(msg.cc)
        if msg.bcc:
            recipients.extend(msg.bcc)
            
        return recipients
    
    def send_batch(self, messages: List[EmailMessage], delay: float = 1.0) -> List[DeliveryRecord]:
        """Send multiple emails with optional delay between each"""
        results = []
        
        for i, msg in enumerate(messages):
            self.logger.info(f"Sending batch email {i+1}/{len(messages)}")
            result = self.send(msg)
            results.append(result)
            
            if delay > 0 and i < len(messages) - 1:
                time.sleep(delay)
                
        return results
    
    def send_from_csv(self, csv_path: str, template_msg: EmailMessage, 
                      email_column: str = "email", delay: float = 1.0) -> List[DeliveryRecord]:
        """Send emails using data from CSV file"""
        messages = []
        
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Create message for this recipient
                msg = EmailMessage(
                    to_email=row[email_column],
                    subject=template_msg.subject,
                    body=template_msg.body,
                    html_body=template_msg.html_body,
                    attachments=template_msg.attachments,
                    template_vars=row  # CSV columns become template variables
                )
                messages.append(msg)
        
        return self.send_batch(messages, delay)
    
    def schedule_email(self, message: EmailMessage, send_time: datetime) -> str:
        """Schedule an email to be sent at a specific time"""
        job_id = f"scheduled_{datetime.now().timestamp()}"
        
        def job():
            self.send(message)
            
        # Schedule the job
        schedule.every().day.at(send_time.strftime("%H:%M")).do(job)
        
        self.logger.info(f"Email scheduled for {send_time}")
        return job_id
    
    def start_scheduler(self):
        """Start the background scheduler thread"""
        self._running = True
        
        def run_scheduler():
            while self._running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
                
        self._scheduler_thread = threading.Thread(target=run_scheduler)
        self._scheduler_thread.daemon = True
        self._scheduler_thread.start()
        self.logger.info("Scheduler started")
    
    def stop_scheduler(self):
        """Stop the background scheduler"""
        self._running = False
        if self._scheduler_thread:
            self._scheduler_thread.join()
        self.logger.info("Scheduler stopped")
    
    def get_delivery_report(self) -> Dict:
        """Generate delivery statistics report"""
        total = len(self.delivery_log)
        sent = sum(1 for r in self.delivery_log if r.status == "sent")
        failed = sum(1 for r in self.delivery_log if r.status == "failed")
        
        return {
            "total": total,
            "sent": sent,
            "failed": failed,
            "success_rate": (sent / total * 100) if total > 0 else 0,
            "records": [asdict(r) for r in self.delivery_log]
        }
    
    def export_delivery_log(self, filepath: str):
        """Export delivery log to JSON file"""
        report = self.get_delivery_report()
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, default=str)
        self.logger.info(f"Delivery log exported to {filepath}")
    
    def save_config(self, filepath: str):
        """Save current configuration to JSON file"""
        config_dict = asdict(self.config)
        with open(filepath, 'w') as f:
            json.dump(config_dict, f, indent=2)
    
    @classmethod
    def load_config(cls, filepath: str) -> EmailConfig:
        """Load configuration from JSON file"""
        with open(filepath, 'r') as f:
            config_dict = json.load(f)
        return EmailConfig(**config_dict)


# Example usage and test functions
def example_basic_send():
    """Example: Send a basic email"""
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password",
        from_name="Email Agent"
    )
    
    agent = EmailDeliveryAgent(config)
    
    message = EmailMessage(
        to_email="recipient@example.com",
        subject="Test Email from Agent",
        body="Hello! This is a test email from the Email Delivery Agent.",
        html_body="<h1>Hello!</h1><p>This is a test email from the <b>Email Delivery Agent</b>.</p>"
    )
    
    result = agent.send(message)
    print(f"Delivery status: {result.status}")


def example_template_send():
    """Example: Send email using template"""
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password"
    )
    
    agent = EmailDeliveryAgent(config)
    
    # Template with variables
    html_template = """
    <html>
        <body>
            <h1>Hello {{ name }}!</h1>
            <p>Welcome to {{ company }}. Your account is ready.</p>
            <p>Your username: {{ username }}</p>
        </body>
    </html>
    """
    
    message = EmailMessage(
        to_email="user@example.com",
        subject="Welcome to Our Service",
        body="Welcome email",
        html_body=html_template,
        template_vars={
            "name": "John Doe",
            "company": "TechCorp",
            "username": "johndoe123"
        }
    )
    
    agent.send(message)


def example_batch_send():
    """Example: Send batch emails from CSV"""
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password"
    )
    
    agent = EmailDeliveryAgent(config)
    
    template = EmailMessage(
        subject="Hello {{ name }}",
        body="Hi {{ name }}, your code is {{ code }}",
        html_body="<p>Hi <b>{{ name }}</b>, your code is <code>{{ code }}</code></p>"
    )
    
    # CSV should have columns: email, name, code
    results = agent.send_from_csv("recipients.csv", template)
    
    for r in results:
        print(f"{r.to_email}: {r.status}")


if __name__ == "__main__":
    print("Email Delivery Agent")
    print("=" * 50)
    print("\nAvailable functions:")
    print("- example_basic_send(): Send a basic email")
    print("- example_template_send(): Send templated email")
    print("- example_batch_send(): Batch send from CSV")
    print("\nImport and use EmailDeliveryAgent class for custom implementations")
