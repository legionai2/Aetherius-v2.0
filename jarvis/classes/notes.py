"""
Notes Manager - Encrypted quick notes with search and tagging.
"""

import json
import os
from datetime import datetime
from cryptography.fernet import Fernet


NOTES_FILE = "notes.enc"


class NotesManager:
    """
    Encrypted note-taking system with search and tagging capabilities.
    """
    
    def __init__(self, cipher):
        """Initialize notes manager with encryption cipher."""
        self.cipher = cipher
        self.notes = self._load_notes()
        # Persistent counter for unique note IDs
        self.next_id = max([n['id'] for n in self.notes], default=0) + 1
    
    def _load_notes(self):
        """Load and decrypt notes from file."""
        if os.path.exists(NOTES_FILE):
            try:
                with open(NOTES_FILE, "rb") as f:
                    data = self.cipher.decrypt(f.read())
                return json.loads(data.decode())
            except Exception:
                return []
        return []
    
    def _save_notes(self):
        """Encrypt and save notes to file."""
        encrypted = self.cipher.encrypt(json.dumps(self.notes).encode())
        with open(NOTES_FILE, "wb") as f:
            f.write(encrypted)
        os.chmod(NOTES_FILE, 0o600)  # Secure permissions
    
    def add_note(self, content, tags=None):
        """
        Add a new note.
        
        Args:
            content (str): Note content
            tags (list): Optional tags for categorization
            
        Returns:
            str: Confirmation message
        """
        note = {
            "id": self.next_id,
            "content": content,
            "tags": tags or [],
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modified": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.notes.append(note)
        self.next_id += 1
        self._save_notes()
        
        tag_str = f" [Tags: {', '.join(tags)}]" if tags else ""
        return f"📝 Note #{note['id']} saved{tag_str}"
    
    def search_notes(self, keyword):
        """
        Search notes by keyword.
        
        Args:
            keyword (str): Search term
            
        Returns:
            str: Matching notes
        """
        matches = [n for n in self.notes if keyword.lower() in n['content'].lower() or 
                   keyword.lower() in [t.lower() for t in n.get('tags', [])]]
        
        if not matches:
            return f"🔍 No notes found matching '{keyword}'"
        
        result = f"🔍 Found {len(matches)} note(s) matching '{keyword}':\n" + "=" * 50 + "\n"
        for note in matches:
            tags = f" [Tags: {', '.join(note.get('tags', []))}]" if note.get('tags') else ""
            result += f"\n#{note['id']} ({note['created']}){tags}\n{note['content']}\n"
        
        return result
    
    def list_notes(self, limit=10):
        """
        List recent notes.
        
        Args:
            limit (int): Number of notes to show
            
        Returns:
            str: Recent notes
        """
        if not self.notes:
            return "📝 No notes yet. Create one with: note <your text>"
        
        recent = self.notes[-limit:][::-1]  # Last N notes, reversed
        
        result = f"📝 **Recent Notes** (showing {len(recent)} of {len(self.notes)})\n" + "=" * 50 + "\n"
        for note in recent:
            tags = f" [Tags: {', '.join(note.get('tags', []))}]" if note.get('tags') else ""
            preview = note['content'][:80] + "..." if len(note['content']) > 80 else note['content']
            result += f"\n#{note['id']} ({note['created']}){tags}\n{preview}\n"
        
        return result
    
    def delete_note(self, note_id):
        """
        Delete a note.
        
        Args:
            note_id (int): Note ID
            
        Returns:
            str: Confirmation message
        """
        for i, note in enumerate(self.notes):
            if note['id'] == note_id:
                content_preview = note['content'][:50]
                self.notes.pop(i)
                self._save_notes()
                return f"🗑️ Note #{note_id} deleted: {content_preview}..."
        
        return f"❌ Note #{note_id} not found"
    
    def get_note_count(self):
        """Get total note count."""
        return len(self.notes)
