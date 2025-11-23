"""
Secure notification system for email and social media.

Supports ProtonMail email notifications and optional X (Twitter) posting.
Credentials are loaded from environment variables for security.
"""

import os


class SecureChannel:
    """
    Secure notification system for email and social media.
    
    Supports ProtonMail email notifications and optional X (Twitter) posting.
    Credentials are loaded from environment variables for security.
    """
    
    def __init__(self, offline_mode=False):
        """Initialize SecureChannel with email and social media credentials."""
        self.offline_mode = offline_mode
        self.email_from = "legionai@proton.me"  # Sender email
        self.email_to = os.getenv('NOTIFICATION_EMAIL', "legionai@proton.me")  # Receiver
        self.smtp_server = "smtp.protonmail.com"
        self.smtp_port = 587
        self.username = os.getenv('PROTON_USERNAME')  # Set via secrets
        self.password = os.getenv('PROTON_PASSWORD')  # Set via secrets
        
        # For X (Twitter) - optional, requires tweepy package
        self.x_api_key = os.getenv('X_API_KEY')
        # Note: Full X/Twitter integration requires tweepy package
        # Uncomment and install tweepy if needed:
        # import tweepy
        # self.client = tweepy.Client(bearer_token=self.x_api_key, ...)

    def send_email_notification(self, subject, body):
        """
        Send email notification via ProtonMail SMTP.
        
        Args:
            subject (str): Email subject line
            body (str): Email message body
            
        Returns:
            str: Success or error message
        """
        # Check offline mode
        if self.offline_mode:
            return "Offline Mode: Email notifications disabled."
        
        # Check if credentials are configured
        if not self.username or not self.password:
            return "Email notifications not configured. Set PROTON_USERNAME and PROTON_PASSWORD environment variables."
        
        try:
            import smtplib
            from email.mime.text import MIMEText
            
            msg = MIMEText(body)
            msg['Subject'] = subject
            msg['From'] = self.email_from
            msg['To'] = self.email_to
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.sendmail(self.email_from, self.email_to, msg.as_string())
            return "✉️ Notification sent successfully via ProtonMail."
        except Exception as e:
            return f"❌ Error sending email: {str(e)}"

    def post_to_x(self, message):
        """
        Post message to X (Twitter).
        
        Args:
            message (str): Tweet content (max 280 characters)
            
        Returns:
            str: Success message or error
        """
        # Check offline mode
        if self.offline_mode:
            return "Offline Mode: X posting disabled."
        
        if not self.x_api_key:
            return "X API not configured. Set X_API_KEY environment variable."
        
        # Placeholder for X/Twitter integration
        # Full implementation requires tweepy package:
        # try:
        #     import tweepy
        #     auth = tweepy.OAuth1UserHandler(consumer_key, consumer_secret, 
        #                                     access_token, access_token_secret)
        #     api = tweepy.API(auth)
        #     api.update_status(message)
        #     return f"🐦 Posted to @LegionAI: {message}"
        # except Exception as e:
        #     return f"Error posting to X: {str(e)}"
        
        return f"📱 X posting not yet implemented. Would post: '{message[:50]}...'"
