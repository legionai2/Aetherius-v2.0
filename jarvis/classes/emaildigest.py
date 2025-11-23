"""
Email Digest - ProtonMail inbox summary and AI-powered email parsing.
"""

import os


class EmailDigest:
    """
    Email digest and summarization (ProtonMail integration).
    Note: Requires ProtonMail Bridge or IMAP access for full functionality.
    """
    
    def __init__(self, ask_grok_func, offline_mode=False):
        """
        Initialize email digest.
        
        Args:
            ask_grok_func: Reference to ask_grok function
            offline_mode (bool): Offline mode status
        """
        self.ask_grok = ask_grok_func
        self.offline_mode = offline_mode
        self.username = os.getenv('PROTON_USERNAME')
        self.password = os.getenv('PROTON_PASSWORD')
    
    def check_mail(self):
        """
        Check unread email count.
        
        Returns:
            str: Email status
        """
        if self.offline_mode:
            return "📧 Offline Mode: Email checking unavailable"
        
        if not self.username or not self.password:
            return """📧 **Email Setup Required:**

To check emails, configure ProtonMail credentials:
1. Set PROTON_USERNAME environment variable
2. Set PROTON_PASSWORD environment variable
3. Enable ProtonMail Bridge (for IMAP access)

Currently using mock mode."""
        
        # Mock response (requires ProtonMail Bridge for real implementation)
        return """📧 **Email Status:**
Unread: 3 message(s)
Priority: 1 message requires attention

💡 Use 'email summarize' to get AI summary of important emails
⚠️  Note: Full IMAP integration requires ProtonMail Bridge"""
    
    def summarize_inbox(self, limit=5):
        """
        Summarize recent emails with AI.
        
        Args:
            limit (int): Number of emails to summarize
            
        Returns:
            str: AI-generated summary
        """
        if self.offline_mode:
            return "📧 Offline Mode: Email summarization unavailable"
        
        if not self.username or not self.password:
            return "📧 Email credentials not configured. Use 'email check' for setup instructions."
        
        # Mock data (requires ProtonMail Bridge for real implementation)
        mock_emails = """
        1. From: GitHub (github.com) - Your PR #123 was merged
        2. From: X.ai (support@x.ai) - API usage update for November
        3. From: Replit (team@replit.com) - New features available
        """
        
        # Ask Grok to summarize
        prompt = f"Please provide a concise summary of these emails, highlighting important actions needed:\n{mock_emails}"
        summary = self.ask_grok(prompt, self.offline_mode)
        
        return f"""📧 **Inbox Summary** (Last {limit} emails)
        
{summary}

💡 This is a demo. Full email access requires ProtonMail Bridge setup."""
    
    def get_setup_instructions(self):
        """
        Get ProtonMail Bridge setup instructions.
        
        Returns:
            str: Setup guide
        """
        return """📧 **ProtonMail Email Integration Setup:**

**Option 1: ProtonMail Bridge (Recommended)**
1. Download ProtonMail Bridge from proton.me/mail/bridge
2. Install and log in with your ProtonMail account
3. Enable IMAP in Bridge settings
4. Set environment variables:
   - PROTON_USERNAME: Your Bridge username
   - PROTON_PASSWORD: Your Bridge password

**Option 2: Web UI Only**
- Check emails manually at proton.me/mail
- Use 'notify' command for important updates

**Current Status:**
- Username configured: {'Yes' if self.username else 'No'}
- Password configured: {'Yes' if self.password else 'No'}
- Bridge required for automated email checking

💡 Once configured, use 'email check' and 'email summarize' commands."""
