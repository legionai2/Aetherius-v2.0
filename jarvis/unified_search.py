"""
Unified Search - Cross-module search across tasks, notes, files, clipboard, emails.
Phase 3: Leverages TF-IDF from Phase 1 for semantic matching.
Enhanced with semantic RAG code search using dynamic_threshold.
"""

from typing import List, Dict, Any, Optional, Tuple
import os
import re
import math
from collections import Counter


def dynamic_threshold(query: str, result_count: int, base_threshold: float = 0.3) -> float:
    """
    Calculate dynamic similarity threshold based on query and results.
    
    Args:
        query: Search query
        result_count: Number of results found
        base_threshold: Starting threshold value
        
    Returns:
        Adjusted threshold value
    """
    query_length = len(query.split())
    if query_length <= 2:
        threshold = base_threshold * 0.8
    elif query_length <= 5:
        threshold = base_threshold
    else:
        threshold = base_threshold * 1.2
    
    if result_count == 0:
        threshold = max(0.1, threshold * 0.5)
    elif result_count > 50:
        threshold = min(0.9, threshold * 1.3)
    
    return threshold


class SemanticCodeSearch:
    """
    Semantic code search using TF-IDF with dynamic thresholding.
    Optimized for code patterns and identifiers.
    """
    
    def __init__(self):
        self.document_vectors: Dict[str, Dict[str, float]] = {}
        self.idf_cache: Dict[str, float] = {}
        self.code_patterns = [
            r'\bdef\s+(\w+)',
            r'\bclass\s+(\w+)',
            r'\bimport\s+(\w+)',
            r'\bfrom\s+(\w+)',
            r'(\w+)\s*=\s*',
            r'\.(\w+)\(',
        ]
    
    def _tokenize_code(self, code: str) -> List[str]:
        """Tokenize code into meaningful tokens."""
        tokens = []
        
        words = re.findall(r'\b\w+\b', code.lower())
        tokens.extend(words)
        
        for pattern in self.code_patterns:
            matches = re.findall(pattern, code)
            tokens.extend([m.lower() for m in matches if isinstance(m, str)])
        
        camel_case = re.findall(r'[A-Z][a-z]+', code)
        tokens.extend([c.lower() for c in camel_case])
        
        return tokens
    
    def _calculate_tf(self, tokens: List[str]) -> Dict[str, float]:
        """Calculate term frequency for tokens."""
        tf = Counter(tokens)
        total = len(tokens) or 1
        return {term: count / total for term, count in tf.items()}
    
    def _calculate_idf(self, term: str, documents: List[List[str]]) -> float:
        """Calculate inverse document frequency for term."""
        if term in self.idf_cache:
            return self.idf_cache[term]
        
        doc_count = sum(1 for doc in documents if term in doc)
        idf = math.log((len(documents) + 1) / (doc_count + 1)) + 1
        self.idf_cache[term] = idf
        return idf
    
    def index_code(self, doc_id: str, code: str):
        """Index a code document for search."""
        tokens = self._tokenize_code(code)
        tf = self._calculate_tf(tokens)
        self.document_vectors[doc_id] = {"tf": tf, "tokens": tokens, "code": code}
    
    def search(self, query: str, top_k: int = 10) -> List[Tuple[str, float, str]]:
        """
        Search indexed code with semantic matching.
        
        Args:
            query: Search query
            top_k: Maximum results to return
            
        Returns:
            List of (doc_id, score, code_snippet) tuples
        """
        if not self.document_vectors:
            return []
        
        query_tokens = self._tokenize_code(query)
        query_tf = self._calculate_tf(query_tokens)
        
        all_docs = [v["tokens"] for v in self.document_vectors.values()]
        
        results = []
        for doc_id, doc_data in self.document_vectors.items():
            score = 0.0
            doc_tf = doc_data["tf"]
            
            for term, tf in query_tf.items():
                if term in doc_tf:
                    idf = self._calculate_idf(term, all_docs)
                    score += tf * idf * doc_tf[term] * idf
            
            if score > 0:
                results.append((doc_id, score, doc_data["code"][:200]))
        
        results.sort(key=lambda x: x[1], reverse=True)
        
        threshold = dynamic_threshold(query, len(results))
        max_score = results[0][1] if results else 1
        results = [(d, s, c) for d, s, c in results if s / max_score >= threshold]
        
        return results[:top_k]


class UnifiedSearch:
    """
    Unified search engine querying across multiple data sources.
    Uses TF-IDF semantic search where available (notes), keyword search elsewhere.
    """
    
    def __init__(self, tasks=None, notes=None, clipboard=None, file_search=None, email_digest=None, code_search=None):
        """
        Initialize unified search with module references.
        
        Args:
            tasks: TaskManager instance
            notes: NotesManager instance
            clipboard: ClipboardManager instance
            file_search: FileSearch instance
            email_digest: EmailDigest instance
            code_search: SemanticCodeSearch instance (optional)
        """
        self.tasks = tasks
        self.notes = notes
        self.clipboard = clipboard
        self.file_search = file_search
        self.email_digest = email_digest
        self.code_search = code_search or SemanticCodeSearch()
    
    def search_all(self, query: str, limit: int = 10) -> Dict[str, List[Dict[str, Any]]]:
        """
        Search across all available modules (Phase 3).
        
        Args:
            query: Search query string
            limit: Max results per module (default 10)
            
        Returns:
            dict: Results grouped by module {module_name: [results]}
        """
        results = {
            "tasks": [],
            "notes": [],
            "clipboard": [],
            "files": [],
            "emails": [],
            "code": [],
            "summary": {}
        }
        
        # Search tasks
        if self.tasks:
            results["tasks"] = self._search_tasks(query, limit)
        
        # Search notes (uses TF-IDF from Phase 1)
        if self.notes:
            results["notes"] = self._search_notes(query, limit)
        
        # Search clipboard
        if self.clipboard:
            results["clipboard"] = self._search_clipboard(query, limit)
        
        # Search files
        if self.file_search:
            results["files"] = self._search_files(query, limit)
        
        # Search emails
        if self.email_digest:
            results["emails"] = self._search_emails(query, limit)
        
        # Search code (semantic RAG)
        if self.code_search and self.code_search.document_vectors:
            results["code"] = self._search_code(query, limit)
        
        # Generate summary
        total_results = sum(len(results[k]) for k in results if k != "summary")
        results["summary"] = {
            "total_results": total_results,
            "query": query,
            "modules_searched": [k for k in results if k != "summary" and len(results[k]) > 0]
        }
        
        return results
    
    def _search_tasks(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Search tasks by keyword matching."""
        matches = []
        query_lower = query.lower()
        
        try:
            for idx, task in enumerate(self.tasks.tasks, 1):
                if query_lower in task.get("description", "").lower():
                    matches.append({
                        "id": idx,
                        "type": "task",
                        "description": task["description"],
                        "priority": task.get("priority", "medium"),
                        "completed": task.get("completed", False),
                        "relevance": 1.0 if task["description"].lower() == query_lower else 0.7
                    })
                    
                    if len(matches) >= limit:
                        break
        except Exception:
            pass
        
        return matches
    
    def _search_notes(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Search notes using TF-IDF semantic search (Phase 1)."""
        matches = []
        query_lower = query.lower()
        
        try:
            # Try semantic search first (Phase 1 enhancement)
            if hasattr(self.notes, 'semantic_search') and len(self.notes.notes) > 1:
                result_text = self.notes.semantic_search(query, top_k=limit)
                
                # Parse semantic search results
                for idx, note in enumerate(self.notes.notes, 1):
                    note_text = note.get("content", "")
                    if query_lower in note_text.lower() or str(idx) in result_text:
                        matches.append({
                            "id": idx,
                            "type": "note",
                            "content": note_text[:200] + "..." if len(note_text) > 200 else note_text,
                            "timestamp": note.get("timestamp", ""),
                            "relevance": 0.9
                        })
                        
                        if len(matches) >= limit:
                            break
            else:
                # Fallback to keyword search
                for idx, note in enumerate(self.notes.notes, 1):
                    note_text = note.get("content", "")
                    if query_lower in note_text.lower():
                        matches.append({
                            "id": idx,
                            "type": "note",
                            "content": note_text[:200] + "..." if len(note_text) > 200 else note_text,
                            "timestamp": note.get("timestamp", ""),
                            "relevance": 0.8
                        })
                        
                        if len(matches) >= limit:
                            break
        except Exception:
            pass
        
        return matches
    
    def _search_clipboard(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Search clipboard history."""
        matches = []
        query_lower = query.lower()
        
        try:
            for idx, clip in enumerate(self.clipboard.clips, 1):
                content = clip.get("content", "")
                if query_lower in content.lower():
                    matches.append({
                        "id": idx,
                        "type": "clipboard",
                        "content": content[:150] + "..." if len(content) > 150 else content,
                        "timestamp": clip.get("timestamp", ""),
                        "relevance": 0.7
                    })
                    
                    if len(matches) >= limit:
                        break
        except Exception:
            pass
        
        return matches
    
    def _search_code(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Search code using semantic RAG with dynamic threshold."""
        matches = []
        try:
            results = self.code_search.search(query, top_k=limit)
            for doc_id, score, snippet in results:
                matches.append({
                    "type": "code",
                    "doc_id": doc_id,
                    "snippet": snippet,
                    "score": score,
                    "relevance": min(1.0, score)
                })
        except Exception:
            pass
        return matches
    
    def _search_files(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Search files by name or path."""
        matches = []
        query_lower = query.lower()
        
        try:
            # Search in current directory
            for root, dirs, files in os.walk(".", followlinks=False):
                # Skip hidden directories and common excludes
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', '__pycache__', 'venv']]
                
                for file in files:
                    if query_lower in file.lower():
                        full_path = os.path.join(root, file)
                        matches.append({
                            "type": "file",
                            "path": full_path,
                            "name": file,
                            "size": os.path.getsize(full_path) if os.path.exists(full_path) else 0,
                            "relevance": 1.0 if file.lower() == query_lower else 0.6
                        })
                        
                        if len(matches) >= limit:
                            return matches
        except Exception:
            pass
        
        return matches
    
    def _search_emails(self, query: str, limit: int) -> List[Dict[str, Any]]:
        """Search email digest summaries."""
        matches = []
        query_lower = query.lower()
        
        try:
            # Email digest typically stores recent summaries
            if hasattr(self.email_digest, 'summaries'):
                for idx, email in enumerate(self.email_digest.summaries[:limit], 1):
                    subject = email.get("subject", "")
                    body = email.get("body", "")
                    
                    if query_lower in subject.lower() or query_lower in body.lower():
                        matches.append({
                            "id": idx,
                            "type": "email",
                            "subject": subject,
                            "preview": body[:150] + "..." if len(body) > 150 else body,
                            "timestamp": email.get("timestamp", ""),
                            "relevance": 0.8
                        })
                        
                        if len(matches) >= limit:
                            break
        except Exception:
            pass
        
        return matches
    
    def format_results(self, results: Dict[str, List[Dict[str, Any]]]) -> str:
        """
        Format search results for display.
        
        Args:
            results: Search results from search_all()
            
        Returns:
            str: Formatted results string
        """
        summary = results.get("summary", {})
        total = summary.get("total_results", 0)
        query = summary.get("query", "")
        
        if total == 0:
            return f"🔍 No results found for '{query}'"
        
        output = f"""🔍 **Unified Search Results for '{query}'**
{'=' * 60}
Found {total} result(s) across {len(summary.get('modules_searched', []))} module(s)
"""
        
        # Tasks
        if results.get("tasks"):
            output += f"\n📋 **TASKS** ({len(results['tasks'])} found):\n"
            for task in results["tasks"][:5]:
                status = "✓" if task["completed"] else "○"
                output += f"  {status} #{task['id']}: {task['description']} [{task['priority']}]\n"
        
        # Notes
        if results.get("notes"):
            output += f"\n📝 **NOTES** ({len(results['notes'])} found):\n"
            for note in results["notes"][:5]:
                output += f"  • Note #{note['id']}: {note['content']}\n"
        
        # Clipboard
        if results.get("clipboard"):
            output += f"\n📋 **CLIPBOARD** ({len(results['clipboard'])} found):\n"
            for clip in results["clipboard"][:3]:
                output += f"  • Clip #{clip['id']}: {clip['content']}\n"
        
        # Files
        if results.get("files"):
            output += f"\n📁 **FILES** ({len(results['files'])} found):\n"
            for file in results["files"][:5]:
                output += f"  • {file['path']}\n"
        
        # Emails
        if results.get("emails"):
            output += f"\n📧 **EMAILS** ({len(results['emails'])} found):\n"
            for email in results["emails"][:3]:
                output += f"  • {email['subject']}\n"
        
        output += "\n" + "=" * 60
        return output
