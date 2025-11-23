"""
Document Summarizer - Summarize files and URLs via Grok API.
"""

import os
import requests


class DocumentSummarizer:
    """
    Summarize documents and web pages using Grok API.
    """
    
    def __init__(self, ask_grok_func, offline_mode=False):
        """
        Initialize summarizer.
        
        Args:
            ask_grok_func: Reference to ask_grok function from utils
            offline_mode (bool): Whether offline mode is enabled
        """
        self.ask_grok = ask_grok_func
        self.offline_mode = offline_mode
    
    def summarize_file(self, filepath):
        """
        Summarize a local file.
        
        Args:
            filepath (str): Path to file
            
        Returns:
            str: Summary
        """
        if self.offline_mode:
            return "📄 Offline Mode: Document summarization unavailable"
        
        try:
            if not os.path.exists(filepath):
                return f"❌ File not found: {filepath}"
            
            # Read file content
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            
            # Limit content size (avoid huge API calls)
            max_chars = 15000
            if len(content) > max_chars:
                content = content[:max_chars] + "\n\n[Content truncated...]"
            
            # Ask Grok to summarize
            prompt = f"Please provide a concise summary of the following document:\n\n{content}"
            summary = self.ask_grok(prompt, self.offline_mode)
            
            return f"📄 **Summary of {os.path.basename(filepath)}:**\n\n{summary}"
            
        except UnicodeDecodeError:
            return f"❌ Cannot read file (binary or unsupported encoding): {filepath}"
        except Exception as e:
            return f"❌ Error summarizing file: {str(e)}"
    
    def summarize_url(self, url):
        """
        Summarize a web page.
        
        Args:
            url (str): URL to summarize
            
        Returns:
            str: Summary
        """
        if self.offline_mode:
            return "📄 Offline Mode: URL summarization unavailable"
        
        try:
            # Fetch webpage content
            response = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            if response.status_code != 200:
                return f"❌ Failed to fetch URL: HTTP {response.status_code}"
            
            # Extract text content (simple approach)
            text = response.text
            
            # Basic HTML cleaning (remove tags)
            import re
            text = re.sub(r'<script.*?</script>', '', text, flags=re.DOTALL)
            text = re.sub(r'<style.*?</style>', '', text, flags=re.DOTALL)
            text = re.sub(r'<.*?>', '', text)
            text = re.sub(r'\s+', ' ', text).strip()
            
            # Limit content
            max_chars = 10000
            if len(text) > max_chars:
                text = text[:max_chars] + "\n\n[Content truncated...]"
            
            # Ask Grok to summarize
            prompt = f"Please summarize this web page content:\n\n{text}"
            summary = self.ask_grok(prompt, self.offline_mode)
            
            return f"🌐 **Summary of {url}:**\n\n{summary}"
            
        except requests.exceptions.Timeout:
            return "⏱️ Request timed out. Try again or check the URL."
        except requests.exceptions.RequestException as e:
            return f"❌ Network error: {str(e)}"
        except Exception as e:
            return f"❌ Error: {str(e)}"
