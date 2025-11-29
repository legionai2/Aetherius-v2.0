"""
AI Knowledge Management with Block-Based Databases.
Modular linked entries with RAG/tactics integration and offline SQLite.
"""

import os
import json
import sqlite3
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
from collections import Counter

KB_PATH = "data/knowledge.db"
TACTICS_PATH = "data/tactics_dataset.json"


@dataclass
class KnowledgeBlock:
    """A modular knowledge block with linking."""
    block_id: str
    title: str
    content: str
    tags: List[str]
    links: List[str]
    created: str
    block_type: str = "note"


class KnowledgeManager:
    """
    Block-based knowledge database with semantic search.
    Offline SQLite with RAG and tactical integration.
    """

    def __init__(self, db_path: str = KB_PATH):
        self.db_path = db_path
        self.tactics = self._load_tactics()
        self._init_db()

    def _init_db(self) -> None:
        """Initialize SQLite database."""
        os.makedirs(os.path.dirname(self.db_path) or '.', exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS blocks (
                    block_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    content TEXT,
                    tags TEXT,
                    links TEXT,
                    block_type TEXT DEFAULT 'note',
                    created TEXT
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_tags ON blocks(tags)")

    def _load_tactics(self) -> List[Dict]:
        """Load tactics for semantic matching."""
        try:
            with open(TACTICS_PATH, 'r') as f:
                return json.load(f).get('tactics', [])
        except Exception:
            return []

    def add_block(self, title: str, content: str, tags: List[str] = None,
                  links: List[str] = None, block_type: str = "note") -> str:
        """Add a knowledge block."""
        block_id = f"kb_{datetime.now().timestamp()}"
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO blocks VALUES (?, ?, ?, ?, ?, ?, ?)",
                (block_id, title, content, json.dumps(tags or []),
                 json.dumps(links or []), block_type, datetime.now().isoformat())
            )
        return block_id

    def get_block(self, block_id: str) -> Optional[KnowledgeBlock]:
        """Retrieve a block by ID."""
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT * FROM blocks WHERE block_id = ?", (block_id,)
            ).fetchone()
        if row:
            return KnowledgeBlock(row[0], row[1], row[2], json.loads(row[3]),
                                  json.loads(row[4]), row[6], row[5])
        return None

    def knowledge_block(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Search knowledge blocks with semantic matching.
        Integrates RAG and tactics for enhanced results.
        """
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT block_id, title, content, tags FROM blocks"
            ).fetchall()

        query_tokens = set(query.lower().split())
        scored = []

        for row in rows:
            block_tokens = set(f"{row[1]} {row[2]}".lower().split())
            overlap = len(query_tokens & block_tokens)
            if overlap > 0:
                scored.append((row, overlap))

        tactical = self._find_tactical_match(query)
        if tactical:
            scored.append((("tactical", "Tactical Guidance", tactical, "[]"), 2))

        scored.sort(key=lambda x: x[1], reverse=True)

        return [
            {"block_id": r[0][0], "title": r[0][1], "preview": r[0][2][:150], "score": r[1]}
            for r in scored[:limit]
        ]

    def _find_tactical_match(self, query: str) -> Optional[str]:
        """Find matching tactical guidance."""
        query_lower = query.lower()
        for t in self.tactics:
            prompt = t.get('prompt', '').lower()
            if any(w in prompt for w in query_lower.split()[:2]):
                return t.get('response', '')
        return None

    def link_blocks(self, source_id: str, target_id: str) -> bool:
        """Link two knowledge blocks."""
        block = self.get_block(source_id)
        if not block:
            return False

        links = block.links
        if target_id not in links:
            links.append(target_id)
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "UPDATE blocks SET links = ? WHERE block_id = ?",
                    (json.dumps(links), source_id)
                )
        return True

    def get_linked_blocks(self, block_id: str) -> List[KnowledgeBlock]:
        """Get all blocks linked from a block."""
        block = self.get_block(block_id)
        if not block:
            return []
        return [self.get_block(lid) for lid in block.links if self.get_block(lid)]

    def search_by_tag(self, tag: str) -> List[KnowledgeBlock]:
        """Search blocks by tag."""
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT * FROM blocks WHERE tags LIKE ?", (f'%"{tag}"%',)
            ).fetchall()
        return [KnowledgeBlock(r[0], r[1], r[2], json.loads(r[3]),
                               json.loads(r[4]), r[6], r[5]) for r in rows]
