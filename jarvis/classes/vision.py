"""
Visual Processing - Screenshot analysis and OCR capabilities.
Uses multiprocessing for CPU-bound OCR to keep UI responsive.
"""

import os
import subprocess
from PIL import Image
import pytesseract

from .cpu_pool import run_in_process, _ocr_image


class VisionSystem:
    """
    Computer vision module for screenshot analysis and text extraction.
    Marvel's JARVIS analyzes visual data - this provides basic capabilities.
    Supports offline OCR and optional AI analysis with user consent.
    """
    
    def __init__(self, ask_grok_func, offline_mode=False):
        """
        Initialize vision system.
        
        Args:
            ask_grok_func: Grok API function for image analysis
            offline_mode (bool): Whether to disable AI analysis
        """
        self.ask_grok = ask_grok_func
        self.offline_mode = offline_mode
        self.consent_given = False
        self.screenshot_dir = "screenshots"
        os.makedirs(self.screenshot_dir, exist_ok=True)
    
    def give_consent(self) -> str:
        """Grant consent for AI-powered image analysis."""
        self.consent_given = True
        return "Consent granted for AI image analysis."
    
    def revoke_consent(self) -> str:
        """Revoke consent for AI-powered image analysis."""
        self.consent_given = False
        return "Consent revoked. Only offline OCR will be used."
    
    def take_screenshot(self, filename=None):
        """
        Capture screenshot of current screen.
        
        Args:
            filename (str): Optional filename
            
        Returns:
            str: Screenshot path and status
        """
        try:
            if not filename:
                from datetime import datetime
                filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            
            filepath = os.path.join(self.screenshot_dir, filename)
            
            # Try different screenshot tools based on platform
            try:
                subprocess.run(["scrot", filepath], check=True, timeout=5)
            except (FileNotFoundError, subprocess.CalledProcessError):
                try:
                    subprocess.run(["import", "-window", "root", filepath], check=True, timeout=5)
                except (FileNotFoundError, subprocess.CalledProcessError):
                    return "❌ Screenshot tools not available. Install 'scrot' or 'imagemagick', Sir."
            
            return f"📸 Screenshot captured: {filepath}"
        except Exception as e:
            return f"❌ Screenshot failed: {str(e)}"
    
    def analyze_image(self, image_path, use_multiprocessing=True):
        """
        Analyze image using OCR and AI description.
        Uses multiprocessing for OCR to avoid blocking main thread.
        
        Args:
            image_path (str): Path to image file
            use_multiprocessing (bool): Use separate process for OCR
            
        Returns:
            str: Analysis results
        """
        if not os.path.exists(image_path):
            return f"❌ Image not found: {image_path}"
        
        try:
            img = Image.open(image_path)
            
            if use_multiprocessing:
                try:
                    text = run_in_process(_ocr_image, image_path, timeout=30)
                except (TimeoutError, Exception):
                    text = pytesseract.image_to_string(img)
            else:
                text = pytesseract.image_to_string(img)
            
            result = f"🔍 **Image Analysis: {os.path.basename(image_path)}**\n"
            result += f"📏 Dimensions: {img.size[0]}x{img.size[1]}\n"
            result += f"📄 Format: {img.format}\n\n"
            
            if text.strip():
                result += f"📝 **Extracted Text:**\n{text.strip()}\n"
            else:
                result += "📝 No text detected in image.\n"
            
            if not self.offline_mode and self.consent_given:
                description = self.ask_grok(f"Describe what you see in this image (imagine you can see it). Extracted text: {text[:200]}")
                result += f"\n🤖 **AI Description:**\n{description}"
            elif not self.offline_mode and not self.consent_given:
                result += "\n💡 AI analysis available. Use 'vision consent' to enable."
            
            return result
        except Exception as e:
            return f"❌ Analysis failed: {str(e)}\n💡 Ensure Tesseract is installed: apt-get install tesseract-ocr"
    
    def extract_text(self, image_path, use_multiprocessing=True):
        """
        Extract text from image using OCR.
        Uses multiprocessing for OCR to avoid blocking main thread.
        
        Args:
            image_path (str): Path to image file
            use_multiprocessing (bool): Use separate process for OCR
            
        Returns:
            str: Extracted text
        """
        if not os.path.exists(image_path):
            return f"❌ Image not found: {image_path}"
        
        try:
            if use_multiprocessing:
                try:
                    text = run_in_process(_ocr_image, image_path, timeout=30)
                except (TimeoutError, Exception):
                    img = Image.open(image_path)
                    text = pytesseract.image_to_string(img)
            else:
                img = Image.open(image_path)
                text = pytesseract.image_to_string(img)
            
            if text.strip():
                return f"📝 **Extracted Text:**\n{text.strip()}"
            else:
                return "📝 No text detected in image, Sir."
        except Exception as e:
            return f"❌ OCR failed: {str(e)}"
    
    def list_screenshots(self):
        """
        List all captured screenshots.
        
        Returns:
            str: Screenshot list
        """
        try:
            files = [f for f in os.listdir(self.screenshot_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
            files.sort(reverse=True)
            
            if not files:
                return "📸 No screenshots found. Capture one with 'screenshot'"
            
            result = f"📸 **Screenshots** ({len(files)} total):\n"
            for f in files[:10]:
                result += f"- {f}\n"
            
            if len(files) > 10:
                result += f"\n...and {len(files) - 10} more"
            
            return result
        except Exception as e:
            return f"❌ Error listing screenshots: {str(e)}"
