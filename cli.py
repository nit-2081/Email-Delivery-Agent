#!/usr/bin/env python3
"""
Email Delivery Agent - Command Line Interface
"""

import argparse
import json
import sys
from pathlib import Path
from datetime import datetime
from email_agent import EmailDeliveryAgent, EmailConfig, EmailMessage


def main():
    parser = argparse.ArgumentParser(
        description="Email Delivery Agent - Send emails via command line",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Send a simple email
  python cli.py send -c config.json -t "user@example.com" -s "Hello" -b "Message body"
  
  # Send with HTML
  python cli.py send -c config.json -t "user@example.com" -s "Hello" --html "<h1>Hi</h1>"
  
  # Batch send from CSV
  python cli.py batch -c config.json --csv recipients.csv --template template.json
  
  # View delivery report
  python cli.py report --log email_delivery.log
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Send command
    send_parser = subparsers.add_parser('send', help='Send a single email')
    send_parser.add_argument('-c', '--config', required=True, help='Config file path')
    send_parser.add_argument('-t', '--to', required=True, help='Recipient email')
    send_parser.add_argument('-s', '--subject', required=True, help='Email subject')
    send_parser.add_argument('-b', '--body', help='Plain text body')
    send_parser.add_argument('--html', help='HTML body')
    send_parser.add_argument('-a', '--attach', nargs='+', help='Attachment file(s)')
    send_parser.add_argument('--cc', nargs='+', help='CC recipient(s)')
    send_parser.add_argument('--bcc', nargs='+', help='BCC recipient(s)')
    
    # Batch command
    batch_parser = subparsers.add_parser('batch', help='Send batch emails from CSV')
    batch_parser.add_argument('-c', '--config', required=True, help='Config file path')
    batch_parser.add_argument('--csv', required=True, help='CSV file with recipients')
    batch_parser.add_argument('--template', required=True, help='Template JSON file')
    batch_parser.add_argument('--delay', type=float, default=1.0, help='Delay between emails (seconds)')
    batch_parser.add_argument('--email-column', default='email', help='Email column name in CSV')
    
    # Report command
    report_parser = subparsers.add_parser('report', help='View delivery report')
    report_parser.add_argument('--log', default='email_delivery.log', help='Log file path')
    report_parser.add_argument('--export', help='Export report to JSON file')
    
    # Config command
    config_parser = subparsers.add_parser('config', help='Create configuration file')
    config_parser.add_argument('--server', default='smtp.gmail.com', help='SMTP server')
    config_parser.add_argument('--port', type=int, default=587, help='SMTP port')
    config_parser.add_argument('-u', '--username', required=True, help='SMTP username')
    config_parser.add_argument('-p', '--password', required=True, help='SMTP password')
    config_parser.add_argument('--from-name', help='Display name')
    config_parser.add_argument('--from-email', help='From email address')
    config_parser.add_argument('-o', '--output', default='config.json', help='Output file')
    
    # Template command
    template_parser = subparsers.add_parser('template', help='Create email template')
    template_parser.add_argument('--subject', required=True, help='Email subject')
    template_parser.add_argument('--body', help='Plain text body')
    template_parser.add_argument('--html', help='HTML body file')
    template_parser.add_argument('-o', '--output', default='template.json', help='Output file')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    if args.command == 'send':
        cmd_send(args)
    elif args.command == 'batch':
        cmd_batch(args)
    elif args.command == 'report':
        cmd_report(args)
    elif args.command == 'config':
        cmd_config(args)
    elif args.command == 'template':
        cmd_template(args)


def cmd_send(args):
    """Handle send command"""
    # Load config
    config = EmailDeliveryAgent.load_config(args.config)
    agent = EmailDeliveryAgent(config)
    
    # Create message
    message = EmailMessage(
        to_email=args.to,
        subject=args.subject,
        body=args.body or "",
        html_body=args.html,
        attachments=args.attach,
        cc=args.cc,
        bcc=args.bcc
    )
    
    # Send
    result = agent.send(message)
    
    if result.status == 'sent':
        print(f"✓ Email sent successfully to {args.to}")
    else:
        print(f"✗ Failed to send: {result.error_message}")
        sys.exit(1)


def cmd_batch(args):
    """Handle batch command"""
    # Load config
    config = EmailDeliveryAgent.load_config(args.config)
    agent = EmailDeliveryAgent(config)
    
    # Load template
    with open(args.template, 'r') as f:
        template_data = json.load(f)
    
    template = EmailMessage(
        subject=template_data['subject'],
        body=template_data.get('body', ''),
        html_body=template_data.get('html_body'),
        attachments=template_data.get('attachments')
    )
    
    # Send batch
    print(f"Sending batch emails from {args.csv}...")
    results = agent.send_from_csv(
        args.csv, 
        template, 
        email_column=args.email_column,
        delay=args.delay
    )
    
    # Report results
    sent = sum(1 for r in results if r.status == 'sent')
    failed = sum(1 for r in results if r.status == 'failed')
    
    print(f"\nBatch complete:")
    print(f"  Sent: {sent}")
    print(f"  Failed: {failed}")
    print(f"  Total: {len(results)}")


def cmd_report(args):
    """Handle report command"""
    # This would parse the log file and generate a report
    print("Delivery Report")
    print("=" * 50)
    print(f"Log file: {args.log}")
    print("\nNote: Detailed reporting requires accessing agent's delivery log.")
    print("Use agent.export_delivery_log() in your Python script.")


def cmd_config(args):
    """Handle config command"""
    config = EmailConfig(
        smtp_server=args.server,
        smtp_port=args.port,
        username=args.username,
        password=args.password,
        from_name=args.from_name,
        from_email=args.from_email
    )
    
    config_dict = {
        'smtp_server': config.smtp_server,
        'smtp_port': config.smtp_port,
        'username': config.username,
        'password': config.password,
        'use_tls': True,
        'from_name': config.from_name,
        'from_email': config.from_email
    }
    
    with open(args.output, 'w') as f:
        json.dump(config_dict, f, indent=2)
    
    print(f"✓ Configuration saved to {args.output}")
    print(f"\nSMTP Server: {config.smtp_server}:{config.smtp_port}")
    print(f"Username: {config.username}")


def cmd_template(args):
    """Handle template command"""
    template_data = {
        'subject': args.subject,
        'body': args.body or '',
    }
    
    if args.html:
        with open(args.html, 'r') as f:
            template_data['html_body'] = f.read()
    
    with open(args.output, 'w') as f:
        json.dump(template_data, f, indent=2)
    
    print(f"✓ Template saved to {args.output}")


if __name__ == '__main__':
    main()
