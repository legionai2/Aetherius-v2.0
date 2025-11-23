"""
Vector Search - Semantic search for conversation history using ChromaDB.
"""

import os
from datetime import datetime


class VectorSearch:
    """
    Semantic search for conversation history using ChromaDB embeddings.
    """
    
    def __init__(self):
        """Initialize vector search with ChromaDB."""
        self.client = None
        self.collection = None
        self._initialize()
    
    def _initialize(self):
        """Initialize ChromaDB client and collection."""
        try:
            import chromadb
            from chromadb.config import Settings
            
            # Create persistent client in data directory
            self.client = chromadb.PersistentClient(
                path="data/chroma_db",
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="conversations",
                metadata={"description": "Aetherius conversation history"}
            )
            
        except ImportError:
            self.client = None
            self.collection = None
    
    def add_conversation(self, query, reply, conversation_id=None):
        """
        Add conversation to vector database for semantic search.
        
        Args:
            query (str): User's query
            reply (str): AI's response
            conversation_id (str): Optional ID (defaults to timestamp)
            
        Returns:
            bool: Success status
        """
        if not self.collection:
            return False
        
        try:
            if not conversation_id:
                conversation_id = str(datetime.now().timestamp())
            
            # Combine query and reply for better semantic matching
            document = f"User: {query}\nAssistant: {reply}"
            
            self.collection.add(
                documents=[document],
                ids=[conversation_id],
                metadatas=[{
                    "timestamp": str(datetime.now()),
                    "query": query[:200],  # Store preview
                    "reply": reply[:200]
                }]
            )
            return True
        
        except Exception as e:
            print(f"Error adding to vector DB: {e}")
            return False
    
    def search(self, query, n_results=5):
        """
        Search conversation history semantically.
        
        Args:
            query (str): Search query
            n_results (int): Number of results to return
            
        Returns:
            str: Formatted search results or error message
        """
        if not self.collection:
            return "❌ Vector search not available. Install: pip install chromadb"
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            if not results['documents'] or not results['documents'][0]:
                return "🔍 No matching conversations found."
            
            output = f"🔍 **Found {len(results['documents'][0])} relevant conversations:**\n"
            output += "=" * 60 + "\n\n"
            
            for i, (doc, metadata) in enumerate(zip(results['documents'][0], results['metadatas'][0]), 1):
                timestamp = metadata.get('timestamp', 'Unknown')
                # Format timestamp
                try:
                    dt = datetime.fromisoformat(timestamp)
                    time_str = dt.strftime("%Y-%m-%d %H:%M")
                except:
                    time_str = timestamp[:16] if len(timestamp) > 16 else timestamp
                
                output += f"**Result {i}** ({time_str})\n"
                output += f"{doc}\n"
                output += "-" * 60 + "\n\n"
            
            return output
        
        except Exception as e:
            return f"❌ Search error: {str(e)}"
    
    def get_stats(self):
        """
        Get vector database statistics.
        
        Returns:
            str: Database stats
        """
        if not self.collection:
            return "❌ Vector search not available."
        
        try:
            count = self.collection.count()
            return f"""📊 **Vector Database Stats:**
- Total conversations indexed: {count}
- Collection: conversations
- Backend: ChromaDB (local)
- Storage: data/chroma_db/

💡 Use 'search <query>' to find relevant past conversations."""
        
        except Exception as e:
            return f"❌ Error getting stats: {str(e)}"
    
    def clear(self):
        """
        Clear all conversation history from vector database.
        
        Returns:
            str: Confirmation message
        """
        if not self.collection:
            return "❌ Vector search not available."
        
        try:
            self.client.delete_collection("conversations")
            self.collection = self.client.create_collection(
                name="conversations",
                metadata={"description": "Aetherius conversation history"}
            )
            return "✅ Vector database cleared successfully."
        
        except Exception as e:
            return f"❌ Error clearing database: {str(e)}"
