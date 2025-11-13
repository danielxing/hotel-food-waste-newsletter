#!/usr/bin/env python3
"""
Send newsletter via email using Gmail SMTP.
Can be used for testing locally or automated sending via GitHub Actions.
"""

import os
import smtplib
import yaml
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
import getpass


def load_config():
    """Load configuration from config.yaml"""
    with open('config.yaml', 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def get_latest_newsletter():
    """Get the path to the most recent newsletter"""
    import glob
    newsletters = glob.glob('output/newsletter-*.html')
    if not newsletters:
        print("❌ No newsletter found. Run 'python generate_newsletter.py' first.")
        return None
    return max(newsletters, key=os.path.getmtime)


def send_email(newsletter_path, to_address, from_address, from_password):
    """Send the newsletter via email"""

    # Read newsletter HTML
    with open(newsletter_path, 'r', encoding='utf-8') as f:
        html_content = f.read()

    # Load config
    config = load_config()
    email_config = config.get('email', {})

    # Create message
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f"{email_config.get('subject_prefix', '🍽️ 酒店餐饮食物浪费日报')} - {datetime.now().strftime('%Y-%m-%d')}"
    msg['From'] = f"{email_config.get('from_name', 'Hotel Food Waste Newsletter')} <{from_address}>"
    msg['To'] = to_address

    # Attach HTML content
    html_part = MIMEText(html_content, 'html', 'utf-8')
    msg.attach(html_part)

    try:
        # Connect to Gmail SMTP server
        print("\n📧 Connecting to Gmail SMTP server...")
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(from_address, from_password)

        # Send email
        print(f"📤 Sending email to {to_address}...")
        server.send_message(msg)
        server.quit()

        print(f"✅ Email sent successfully to {to_address}!")
        print(f"📬 Check your inbox (and spam folder just in case)")

        return True

    except smtplib.SMTPAuthenticationError:
        print("\n❌ Authentication failed!")
        print("Please check:")
        print("  1. Your Gmail address is correct")
        print("  2. You're using an App Password (not your regular password)")
        print("  3. 2-Step Verification is enabled on your Google Account")
        return False

    except Exception as e:
        print(f"\n❌ Error sending email: {e}")
        return False


def main():
    """Main execution function"""
    print("=" * 60)
    print("HOTEL FOOD WASTE NEWSLETTER - EMAIL SENDER")
    print("=" * 60)

    # Load config
    config = load_config()
    email_config = config.get('email', {})

    if not email_config.get('enabled', False):
        print("\n⚠️  Email is disabled in config.yaml")
        print("Set 'email.enabled: true' to enable email delivery")
        return

    # Get latest newsletter
    newsletter_path = get_latest_newsletter()
    if not newsletter_path:
        return

    print(f"\n📄 Newsletter: {newsletter_path}")

    # Check if running in GitHub Actions (automated mode)
    if os.getenv('GITHUB_ACTIONS'):
        # Automated mode - use environment variables
        to_address = os.getenv('EMAIL_TO') or email_config.get('to_address')
        from_address = os.getenv('EMAIL_USERNAME')
        from_password = os.getenv('EMAIL_PASSWORD')

        if not all([to_address, from_address, from_password]):
            print("❌ Missing email configuration in GitHub Secrets")
            return

        print(f"📬 Sending to: {to_address}")
        send_email(newsletter_path, to_address, from_address, from_password)

    else:
        # Interactive mode - ask for credentials
        to_address = email_config.get('to_address', '')
        if to_address == 'your-email@gmail.com' or not to_address:
            print("\n⚠️  Please update 'email.to_address' in config.yaml first!")
            to_address = input("\nOr enter your Gmail address now: ").strip()
        else:
            print(f"\n📬 Recipient: {to_address}")
            confirm = input("Is this correct? (y/n): ").strip().lower()
            if confirm != 'y':
                to_address = input("Enter recipient Gmail address: ").strip()

        # Get Gmail credentials
        print("\n🔐 Gmail Credentials")
        print("=" * 60)
        print("NOTE: Use a Gmail App Password, not your regular password!")
        print("Create one at: https://myaccount.google.com/apppasswords")
        print("=" * 60)

        from_address = input("\nYour Gmail address (sender): ").strip()
        from_password = getpass.getpass("Gmail App Password (16 chars): ").strip()

        # Send email
        print("\n" + "=" * 60)
        success = send_email(newsletter_path, to_address, from_address, from_password)
        print("=" * 60)

        if success:
            print("\n✅ TEST SUCCESSFUL!")
            print("\nNext steps:")
            print("1. Check your email inbox")
            print("2. Add these GitHub Secrets for automation:")
            print(f"   - EMAIL_USERNAME: {from_address}")
            print(f"   - EMAIL_PASSWORD: (your 16-character app password)")
            print(f"   - EMAIL_TO: {to_address}")
            print("\n3. Push to GitHub to enable daily automated emails")
        else:
            print("\n❌ TEST FAILED")
            print("Please fix the issues above and try again")


if __name__ == '__main__':
    main()
