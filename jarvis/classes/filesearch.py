"""
File Searcher - Search local files by name and content.
"""

import os
import subprocess


class FileSearcher:
    """
    Local file search by name and content using native system tools.
    Enhanced with input validation to prevent directory traversal attacks.
    """
    
    def __init__(self):
        """Initialize file searcher."""
        self.search_path = os.path.expanduser("~")  # Default to home directory
    
    def _validate_filename(self, filename):
        """
        Validate filename to prevent directory traversal attacks.
        
        Args:
            filename (str): Filename to validate
            
        Returns:
            tuple: (is_valid, error_message)
        """
        # Check for directory traversal patterns
        if ".." in filename:
            return (False, "❌ Invalid filename: directory traversal not allowed")
        
        # Check for absolute paths
        if filename.startswith("/") or filename.startswith("\\"):
            return (False, "❌ Invalid filename: absolute paths not allowed")
        
        # Check for null bytes (potential security issue)
        if "\0" in filename:
            return (False, "❌ Invalid filename: null bytes not allowed")
        
        # Check for shell metacharacters that could cause issues
        dangerous_chars = [";", "|", "&", "$", "`", "(", ")", "{", "}", "<", ">"]
        if any(char in filename for char in dangerous_chars):
            return (False, f"❌ Invalid filename: shell metacharacters not allowed")
        
        return (True, None)
    
    def _validate_directory(self, directory):
        """
        Validate directory path to prevent traversal attacks.
        
        Args:
            directory (str): Directory to validate
            
        Returns:
            tuple: (is_valid, error_message)
        """
        # Convert to absolute path and check if it's within allowed bounds
        try:
            abs_dir = os.path.abspath(directory)
            home_dir = os.path.expanduser("~")
            
            # Ensure directory is within home directory (for security)
            if not abs_dir.startswith(home_dir) and directory != ".":
                return (False, "❌ Invalid directory: must be within home directory or current directory")
            
            return (True, None)
        except Exception as e:
            return (False, f"❌ Invalid directory path: {str(e)}")
    
    def search_by_name(self, filename, directory="."):
        """
        Search for files by name.
        
        Args:
            filename (str): File name to search for
            directory (str): Directory to search in (default: current)
            
        Returns:
            str: Search results
        """
        # Validate inputs
        is_valid, error = self._validate_filename(filename)
        if not is_valid:
            return error
        
        is_valid, error = self._validate_directory(directory)
        if not is_valid:
            return error
        
        try:
            # Use find command (Unix/Linux/Mac)
            cmd = ["find", directory, "-name", f"*{filename}*", "-type", "f"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode != 0:
                return f"❌ Search error: {result.stderr}"
            
            files = result.stdout.strip().split("\n")
            files = [f for f in files if f]  # Remove empty lines
            
            if not files:
                return f"🔍 No files found matching '{filename}'"
            
            # Limit to 50 results
            if len(files) > 50:
                result_str = f"🔍 Found {len(files)} files (showing first 50):\n"
                files = files[:50]
            else:
                result_str = f"🔍 Found {len(files)} file(s):\n"
            
            result_str += "=" * 50 + "\n"
            for file in files:
                result_str += f"📄 {file}\n"
            
            return result_str
            
        except subprocess.TimeoutExpired:
            return "⏱️ Search timed out. Try a more specific path."
        except Exception as e:
            return f"❌ Search error: {str(e)}"
    
    def search_content(self, keyword, directory=".", file_pattern="*"):
        """
        Search for keyword in file contents.
        
        Args:
            keyword (str): Keyword to search for
            directory (str): Directory to search in
            file_pattern (str): File pattern to match (e.g., "*.py")
            
        Returns:
            str: Search results
        """
        # Validate directory
        is_valid, error = self._validate_directory(directory)
        if not is_valid:
            return error
        
        try:
            # Use grep command (Unix/Linux/Mac)
            cmd = ["grep", "-r", "-l", "-i", keyword, directory]
            if file_pattern != "*":
                cmd.extend(["--include", file_pattern])
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            
            if result.returncode == 1:  # No matches found
                return f"🔍 No files contain '{keyword}'"
            elif result.returncode != 0:
                return f"❌ Search error: {result.stderr}"
            
            files = result.stdout.strip().split("\n")
            files = [f for f in files if f]
            
            if not files:
                return f"🔍 No files contain '{keyword}'"
            
            # Limit to 50 results
            if len(files) > 50:
                result_str = f"🔍 Found '{keyword}' in {len(files)} files (showing first 50):\n"
                files = files[:50]
            else:
                result_str = f"🔍 Found '{keyword}' in {len(files)} file(s):\n"
            
            result_str += "=" * 50 + "\n"
            for file in files:
                result_str += f"📄 {file}\n"
            
            return result_str
            
        except subprocess.TimeoutExpired:
            return "⏱️ Search timed out. Try a more specific path."
        except Exception as e:
            return f"❌ Search error: {str(e)}"
    
    def search_files(self, query, directory="."):
        """
        Alias for search_by_name() - search for files by name.
        
        Args:
            query (str): File name to search for
            directory (str): Directory to search in
            
        Returns:
            str: Search results
        """
        return self.search_by_name(query, directory)
    
    def find_recent_files(self, days=7, directory="."):
        """
        Find recently modified files.
        
        Args:
            days (int): Number of days to look back
            directory (str): Directory to search
            
        Returns:
            str: Recently modified files
        """
        try:
            # Use find with mtime
            cmd = ["find", directory, "-type", "f", "-mtime", f"-{days}"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode != 0:
                return f"❌ Search error: {result.stderr}"
            
            files = result.stdout.strip().split("\n")
            files = [f for f in files if f and not f.startswith("./.git")]  # Exclude git files
            
            if not files:
                return f"🔍 No files modified in the last {days} days"
            
            # Sort by modification time and limit to 30
            files_with_time = []
            for file in files[:100]:  # Process max 100 to avoid slowdown
                try:
                    mtime = os.path.getmtime(file)
                    files_with_time.append((file, mtime))
                except OSError:
                    continue
            
            files_with_time.sort(key=lambda x: x[1], reverse=True)
            files_with_time = files_with_time[:30]
            
            result_str = f"🕒 **Recently Modified Files** (Last {days} days)\n" + "=" * 50 + "\n"
            for file, mtime in files_with_time:
                from datetime import datetime
                mod_time = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
                result_str += f"📄 {file}\n   Modified: {mod_time}\n"
            
            return result_str
            
        except Exception as e:
            return f"❌ Error: {str(e)}"
