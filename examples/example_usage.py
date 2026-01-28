#!/usr/bin/env python3
"""
Email Delivery Agent - Usage Examples
"""

import sys
sys.path.insert(0, '..')

from email_agent import EmailDeliveryAgent, EmailConfig, EmailMessage


def example_1_basic_email():
    """Example 1: Send a basic plain text email"""
    print("\n" + "="*60)
    print("Example 1: Basic Email")
    print("="*60)
    
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password",
        from_name="My Application"
    )
    
    agent = EmailDeliveryAgent(config)
    
    message = EmailMessage(
        to_email="recipient@example.com",
        subject="Hello from Email Agent",
        body="This is a test email sent using the Email Delivery Agent."
    )
    
    # result = agent.send(message)
    # print(f"Status: {result.status}")
    print("(Commented out - configure with real credentials to test)")


def example_2_html_email():
    """Example 2: Send HTML email"""
    print("\n" + "="*60)
    print("Example 2: HTML Email")
    print("="*60)
    
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password"
    )
    
    agent = EmailDeliveryAgent(config)
    
    html_content = """
    <html>
        <body style="font-family: Arial, sans-serif;">
            <h1 style="color: #4CAF50;">Hello!</h1>
            <p>This is an <b>HTML</b> email with styling.</p>
            <ul>
                <li>Feature 1</li>
                <li>Feature 2</li>
            </ul>
        </body>
    </html>
    """
    
    message = EmailMessage(
        to_email="recipient@example.com",
        subject="HTML Email Test",
        body="Plain text fallback",
        html_body=html_content
    )
    
    print("HTML email prepared with styling")
    print("(Commented out - configure with real credentials to test)")


def example_3_template_email():
    """Example 3: Send email with template variables"""
    print("\n" + "="*60)
    print("Example 3: Template Email")
    print("="*60)
    
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password"
    )
    
    agent = EmailDeliveryAgent(config)
    
    # Template with Jinja2 variables
    template_html = """
    <html>
        <body>
            <h1>Hello {{ name }}!</h1>
            <p>Welcome to {{ company }}.</p>
            <p>Your account: {{ username }}</p>
            <p>Plan: {{ plan_type }}</p>
        </body>
    </html>
    """
    
    message = EmailMessage(
        to_email="user@example.com",
        subject="Welcome {{ name }} - {{ company }}",
        body="Welcome email",
        html_body=template_html,
        template_vars={
            "name": "Alice Johnson",
            "company": "TechStart",
            "username": "alice_j",
            "plan_type": "Premium"
        }
    )
    
    print("Template variables:")
    print(f"  name: Alice Johnson")
    print(f"  company: TechStart")
    print(f"  username: alice_j")
    print(f"  plan_type: Premium")
    print("(Commented out - configure with real credentials to test)")


def example_4_batch_from_csv():
    """Example 4: Batch send from CSV"""
    print("\n" + "="*60)
    print("Example 4: Batch Email from CSV")
    print("="*60)
    
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password"
    )
    
    agent = EmailDeliveryAgent(config)
    
    template = EmailMessage(
        subject="Hello {{ name }} from {{ company }}",
        body="Hi {{ name }}, welcome!",
        html_body="<p>Hi <b>{{ name }}</b>, welcome to <b>{{ company }}</b>!</p>"
    )
    
    print("CSV format expected:")
    print("  email,name,company")
    print("  john@example.com,John,TechCorp")
    print("  jane@example.com,Jane,InnovateInc")
    print("\nTemplate will use CSV columns as variables")
    print("(Commented out - configure with real credentials to test)")
    # results = agent.send_from_csv("recipients.csv", template)


def example_5_with_attachments():
    """Example 5: Send email with attachments"""
    print("\n" + "="*60)
    print("Example 5: Email with Attachments")
    print("="*60)
    
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password"
    )
    
    agent = EmailDeliveryAgent(config)
    
    message = EmailMessage(
        to_email="recipient@example.com",
        subject="Monthly Report",
        body="Please find the attached monthly report.",
        attachments=[
            "reports/january.pdf",
            "reports/summary.xlsx"
        ]
    )
    
    print("Attachments:")
    print("  - reports/january.pdf")
    print("  - reports/summary.xlsx")
    print("(Commented out - configure with real credentials to test)")


def example_6_delivery_tracking():
    """Example 6: Track delivery status"""
    print("\n" + "="*60)
    print("Example 6: Delivery Tracking")
    print("="*60)
    
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password"
    )
    
    agent = EmailDeliveryAgent(config)
    
    # After sending emails...
    # agent.send(message1)
    # agent.send(message2)
    # agent.send(message3)
    
    # Get delivery report
    report = agent.get_delivery_report()
    print("Delivery Report Structure:")
    print(f"  Total: {report['total']}")
    print(f"  Sent: {report['sent']}")
    print(f"  Failed: {report['failed']}")
    print(f"  Success Rate: {report['success_rate']:.1f}%")
    
    # Export to JSON
    # agent.export_delivery_log("delivery_report.json")
    print("\nCan export to JSON with agent.export_delivery_log()")


def example_7_scheduled_email():
    """Example 7: Schedule email for later"""
    print("\n" + "="*60)
    print("Example 7: Scheduled Email")
    print("="*60)
    
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password"
    )
    
    agent = EmailDeliveryAgent(config)
    
    message = EmailMessage(
        to_email="recipient@example.com",
        subject="Scheduled Reminder",
        body="This is your scheduled reminder email."
    )
    
    from datetime import datetime, timedelta
    
    # Schedule for tomorrow at 9 AM
    send_time = datetime.now() + timedelta(days=1)
    send_time = send_time.replace(hour=9, minute=0, second=0)
    
    job_id = agent.schedule_email(message, send_time)
    agent.start_scheduler()
    
    print(f"Email scheduled for: {send_time}")
    print(f"Job ID: {job_id}")
    print("\nScheduler runs in background thread")
    print("Call agent.stop_scheduler() to stop")


def example_8_cc_bcc():
    """Example 8: Send with CC and BCC"""
    print("\n" + "="*60)
    print("Example 8: CC and BCC")
    print("="*60)
    
    config = EmailConfig(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        username="your_email@gmail.com",
        password="your_app_password"
    )
    
    agent = EmailDeliveryAgent(config)
    
    message = EmailMessage(
        to_email="primary@example.com",
        subject="Team Update",
        body="Important update for the team.",
        cc=["manager@example.com", "supervisor@example.com"],
        bcc=["archive@example.com"]
    )
    
    print("Recipients:")
    print("  To: primary@example.com")
    print("  CC: manager@example.com, supervisor@example.com")
    print("  BCC: archive@example.com")
    print("(Commented out - configure with real credentials to test)")


if __name__ == "__main__":
    print("Email Delivery Agent - Usage Examples")
    print("=" * 60)
    print("\nThese examples demonstrate various features of the agent.")
    print("All sending operations are commented out for safety.")
    print("Configure with real SMTP credentials to test.")
    
    # Run all examples
    example_1_basic_email()
    example_2_html_email()
    example_3_template_email()
    example_4_batch_from_csv()
    example_5_with_attachments()
    example_6_delivery_tracking()
    example_7_scheduled_email()
    example_8_cc_bcc()
    
    print("\n" + "="*60)
    print("All examples completed!")
    print("="*60)
