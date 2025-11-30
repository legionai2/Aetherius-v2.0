"""
Notes Manager - Encrypted quick notes with search and tagging.
Phase 1 enhancements: Counter-based semantic search (no sklearn dependency).
Uses multiprocessing for large note collections to keep UI responsive.
"""

import json
import os
import re
import math
from datetime import datetime
from collections import Counter
from cryptography.fernet import Fernet

from .cpu_pool import map_in_processes, _score_note_chunk, PoolError

NOTES_FILE = "notes.enc"
MULTIPROCESS_THRESHOLD = 50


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
    
    def _tokenize(self, text):
        """Simple tokenizer: lowercase, remove punctuation, split words."""
        return re.findall(r'\b[a-z]+\b', text.lower())
    
    def _cosine_similarity(self, vec1, vec2):
        """Compute cosine similarity between two Counter vectors."""
        intersection = set(vec1.keys()) & set(vec2.keys())
        dot = sum(vec1[k] * vec2[k] for k in intersection)
        mag1 = math.sqrt(sum(v**2 for v in vec1.values()))
        mag2 = math.sqrt(sum(v**2 for v in vec2.values()))
        return dot / (mag1 * mag2) if mag1 and mag2 else 0.0
    
    def semantic_search(self, query, top_k=5, use_multiprocessing=True):
        """
        Counter-based semantic search (no sklearn dependency).
        Uses term frequency vectors for similarity matching.
        Uses multiprocessing for large collections (50+ notes).
        """
        if not self.notes:
            return "📝 No notes to search"
        
        if len(self.notes) < 2:
            return self.search_notes(query)
        
        try:
            query_tokens = self._tokenize(query)
            
            if use_multiprocessing and len(self.notes) >= MULTIPROCESS_THRESHOLD:
                scored = self._parallel_score(query_tokens)
            else:
                query_vec = Counter(query_tokens)
                scored = []
                for note in self.notes:
                    note_vec = Counter(self._tokenize(note['content']))
                    sim = self._cosine_similarity(query_vec, note_vec)
                    if sim > 0:
                        scored.append((note, sim))
            
            scored.sort(key=lambda x: x[1], reverse=True)
            top_notes = scored[:top_k]
            
            if not top_notes:
                return f"🔍 No semantically similar notes found for '{query}'"
            
            result = f"🔍 **Semantic Search Results** for '{query}':\n" + "=" * 50 + "\n"
            for note, score in top_notes:
                tags = f" [Tags: {', '.join(note.get('tags', []))}]" if note.get('tags') else ""
                preview = note['content'][:100] + "..." if len(note['content']) > 100 else note['content']
                result += f"\n#{note['id']} (relevance: {score:.2%}) ({note['created']}){tags}\n{preview}\n"
            
            return result
        except Exception:
            return self.search_notes(query)
    
    def _parallel_score(self, query_tokens):
        """Score notes in parallel using ProcessPoolExecutor."""
        chunk_size = max(10, len(self.notes) // 4)
        chunks = [self.notes[i:i + chunk_size] for i in range(0, len(self.notes), chunk_size)]
        args = [(chunk, query_tokens) for chunk in chunks]
        
        try:
            results = map_in_processes(_score_note_chunk, args, timeout=10)
            scored = []
            for chunk_results in results:
                if chunk_results:
                    scored.extend(chunk_results)
            return scored
        except (PoolError, Exception):
            return self._sequential_score(query_tokens)
    
    def _sequential_score(self, query_tokens):
        """Fallback single-threaded scoring."""
        query_vec = Counter(query_tokens)
        scored = []
        for note in self.notes:
            note_vec = Counter(self._tokenize(note['content']))
            sim = self._cosine_similarity(query_vec, note_vec)
            if sim > 0:
                scored.append((note, sim))
        return scored
    
    # === RAG (Retrieval-Augmented Generation) ===
    
    def rag_notes(self, query: str, ollama_func=None, top_k: int = 3) -> str:
        """
        RAG for notes: retrieve relevant notes, augment with Ollama for generation.
        
        Args:
            query: User question
            ollama_func: Optional Ollama generation function (for online mode)
            top_k: Number of notes to retrieve
            
        Returns:
            str: Generated answer with context from notes
        """
        if not self.notes:
            return "📝 No notes available for RAG. Add some notes first."
        
        query_vec = Counter(self._tokenize(query))
        scored = []
        
        for note in self.notes:
            note_vec = Counter(self._tokenize(note['content']))
            sim = self._cosine_similarity(query_vec, note_vec)
            if sim > 0:
                scored.append((note, sim))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        top_notes = scored[:top_k]
        
        if not top_notes:
            return f"🔍 No relevant notes found for '{query}'"
        
        context = "\n".join([f"- {n['content'][:200]}" for n, _ in top_notes])
        
        if ollama_func:
            try:
                prompt = f"Based on these notes:\n{context}\n\nAnswer: {query}"
                return ollama_func(prompt)
            except Exception:
                pass
        
        return f"📚 **RAG Context** for '{query}':\n{context}\n\n(Offline: Add Ollama for generation)"

    def rag_tactics(self, query: str, tactics_data: list = None) -> str:
        """RAG for tactics: retrieve relevant tactical guidance for strategy queries."""
        if not tactics_data:
            try:
                import json
                with open('data/tactics_dataset.json', 'r') as f:
                    tactics_data = json.load(f).get('tactics', [])
            except Exception:
                return "🎯 Tactics dataset not available. Run offline mock."
        
        if not tactics_data:
            return "🎯 No tactics data for RAG."
        
        query_vec = Counter(self._tokenize(query))
        scored = []
        for t in tactics_data:
            prompt_vec = Counter(self._tokenize(t.get('prompt', '') + ' ' + t.get('response', '')))
            sim = self._cosine_similarity(query_vec, prompt_vec)
            if sim > 0:
                scored.append((t, sim))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        top = scored[:3]
        
        if not top:
            return f"🎯 No tactical guidance found for '{query}'"
        
        result = f"🎯 **Tactical RAG** for '{query}':\n"
        for t, score in top:
            result += f"\n[{t.get('category', 'general')}] {t['response'][:150]}\n"
        return result
