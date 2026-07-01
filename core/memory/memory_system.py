import os
import json
import sqlite3
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

class MemorySystem:
    """
    Manages the agent's memory, including short-term and long-term storage.
    This serves as the core memory system for Agent Reid.
    """
    
    def __init__(self, db_path: str = None):
        """
        Initialize the memory system.
        
        Args:
            db_path: Path to the SQLite database file
        """
        if db_path is None:
            db_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                'data',
                'memory.db'
            )
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.db_path = db_path
        self.short_term_memory = []
        self.initialize_db()
    
    def initialize_db(self):
        """Initialize the SQLite database for long-term memory storage."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create memories table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            source TEXT NOT NULL,
            importance REAL DEFAULT 0.5,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            access_count INTEGER DEFAULT 1
        )
        ''')
        
        # Create memory_tags table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS memory_tags (
            memory_id INTEGER,
            tag TEXT NOT NULL,
            PRIMARY KEY (memory_id, tag),
            FOREIGN KEY (memory_id) REFERENCES memories(id)
        )
        ''')
        
        # Create emotional_memories table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS emotional_memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            memory_id INTEGER,
            emotion TEXT NOT NULL,
            intensity REAL DEFAULT 0.5,
            FOREIGN KEY (memory_id) REFERENCES memories(id)
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_to_short_term_memory(self, content: str, source: str, tags: List[str] = None):
        """
        Add a memory to short-term memory.
        
        Args:
            content: The content of the memory
            source: Source of the memory (e.g., "journal", "blog", "conversation")
            tags: List of tags to associate with the memory
        """
        self.short_term_memory.append({
            "content": content,
            "source": source,
            "tags": tags or [],
            "created_at": datetime.now().isoformat()
        })
        
        # Keep short-term memory manageable
        if len(self.short_term_memory) > 50:
            # Move oldest memories to long-term storage
            oldest_memories = self.short_term_memory[:10]
            self.short_term_memory = self.short_term_memory[10:]
            
            for memory in oldest_memories:
                self.store_long_term_memory(
                    memory["content"],
                    memory["source"],
                    memory["tags"]
                )
    
    def store_long_term_memory(self, content: str, source: str, tags: List[str] = None, importance: float = 0.5):
        """
        Store a memory in long-term memory.
        
        Args:
            content: The content of the memory
            source: Source of the memory
            tags: List of tags to associate with the memory
            importance: Importance score (0.0 to 1.0)
        
        Returns:
            ID of the stored memory
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Insert memory
        cursor.execute(
            "INSERT INTO memories (content, source, importance) VALUES (?, ?, ?)",
            (content, source, importance)
        )
        memory_id = cursor.lastrowid
        
        # Add tags
        if tags:
            for tag in tags:
                cursor.execute(
                    "INSERT INTO memory_tags (memory_id, tag) VALUES (?, ?)",
                    (memory_id, tag)
                )
        
        conn.commit()
        conn.close()
        
        return memory_id
    
    def add_emotional_association(self, memory_id: int, emotion: str, intensity: float = 0.5):
        """
        Associate an emotion with a memory.
        
        Args:
            memory_id: ID of the memory
            emotion: Emotion to associate (e.g., "joy", "sadness", "surprise")
            intensity: Intensity of the emotion (0.0 to 1.0)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO emotional_memories (memory_id, emotion, intensity) VALUES (?, ?, ?)",
            (memory_id, emotion, intensity)
        )
        
        conn.commit()
        conn.close()
    
    def retrieve_memories(self, query: str = None, tags: List[str] = None, source: str = None, limit: int = 10) -> List[Dict]:
        """
        Retrieve memories based on search criteria.
        
        Args:
            query: Text to search for in memory content
            tags: List of tags to filter by
            source: Source to filter by
            limit: Maximum number of memories to return
            
        Returns:
            List of matching memories
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        sql_parts = ["SELECT m.* FROM memories m"]
        params = []
        
        # Add tag filtering if needed
        if tags:
            placeholders = ", ".join(["?"] * len(tags))
            sql_parts.append(f"""
                JOIN (
                    SELECT memory_id, COUNT(tag) as tag_count
                    FROM memory_tags
                    WHERE tag IN ({placeholders})
                    GROUP BY memory_id
                    HAVING tag_count = {len(tags)}
                ) t ON m.id = t.memory_id
            """)
            params.extend(tags)
        
        # Add WHERE clause conditions
        where_conditions = []
        if query:
            where_conditions.append("m.content LIKE ?")
            params.append(f"%{query}%")
        
        if source:
            where_conditions.append("m.source = ?")
            params.append(source)
        
        if where_conditions:
            sql_parts.append("WHERE " + " AND ".join(where_conditions))
        
        # Add ordering and limit
        sql_parts.append("ORDER BY m.importance DESC, m.last_accessed DESC")
        sql_parts.append(f"LIMIT {limit}")
        
        sql = " ".join(sql_parts)
        cursor.execute(sql, params)
        
        # Convert to list of dictionaries
        memories = []
        for row in cursor.fetchall():
            memory = dict(row)
            
            # Get tags for this memory
            cursor.execute(
                "SELECT tag FROM memory_tags WHERE memory_id = ?",
                (memory["id"],)
            )
            memory["tags"] = [tag[0] for tag in cursor.fetchall()]
            
            # Get emotional associations
            cursor.execute(
                "SELECT emotion, intensity FROM emotional_memories WHERE memory_id = ?",
                (memory["id"],)
            )
            memory["emotions"] = [dict(row) for row in cursor.fetchall()]
            
            memories.append(memory)
            
            # Update last accessed time and access count
            cursor.execute(
                "UPDATE memories SET last_accessed = CURRENT_TIMESTAMP, access_count = access_count + 1 WHERE id = ?",
                (memory["id"],)
            )
        
        conn.commit()
        conn.close()
        
        return memories
    
    def get_recent_memories(self, days: int = 7, source: str = None, limit: int = 10) -> List[Dict]:
        """
        Get memories from the recent past.
        
        Args:
            days: Number of days to look back
            source: Optional source filter
            limit: Maximum number of memories to return
            
        Returns:
            List of recent memories
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        sql = """
            SELECT * FROM memories 
            WHERE created_at >= ?
        """
        params = [datetime.now() - timedelta(days=days)]
        
        if source:
            sql += " AND source = ?"
            params.append(source)
        
        sql += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(sql, params)
        
        # Convert to list of dictionaries
        memories = []
        for row in cursor.fetchall():
            memory = dict(row)
            
            # Get tags for this memory
            cursor.execute(
                "SELECT tag FROM memory_tags WHERE memory_id = ?",
                (memory["id"],)
            )
            memory["tags"] = [tag[0] for tag in cursor.fetchall()]
            
            memories.append(memory)
        
        conn.close()
        
        return memories
    
    def get_emotional_memories(self, emotion: str, intensity_threshold: float = 0.5, limit: int = 10) -> List[Dict]:
        """
        Get memories associated with a specific emotion.
        
        Args:
            emotion: Emotion to filter by
            intensity_threshold: Minimum intensity threshold
            limit: Maximum number of memories to return
            
        Returns:
            List of emotional memories
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT m.*, em.emotion, em.intensity
            FROM memories m
            JOIN emotional_memories em ON m.id = em.memory_id
            WHERE em.emotion = ? AND em.intensity >= ?
            ORDER BY em.intensity DESC
            LIMIT ?
        """, (emotion, intensity_threshold, limit))
        
        # Convert to list of dictionaries
        memories = []
        for row in cursor.fetchall():
            memory = dict(row)
            
            # Get tags for this memory
            cursor.execute(
                "SELECT tag FROM memory_tags WHERE memory_id = ?",
                (memory["id"],)
            )
            memory["tags"] = [tag[0] for tag in cursor.fetchall()]
            
            memories.append(memory)
        
        conn.close()
        
        return memories
    
    def get_memory_by_id(self, memory_id: int) -> Optional[Dict]:
        """
        Get a specific memory by ID.
        
        Args:
            memory_id: ID of the memory to retrieve
            
        Returns:
            Memory dictionary or None if not found
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM memories WHERE id = ?", (memory_id,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return None
        
        memory = dict(row)
        
        # Get tags for this memory
        cursor.execute(
            "SELECT tag FROM memory_tags WHERE memory_id = ?",
            (memory["id"],)
        )
        memory["tags"] = [tag[0] for tag in cursor.fetchall()]
        
        # Get emotional associations
        cursor.execute(
            "SELECT emotion, intensity FROM emotional_memories WHERE memory_id = ?",
            (memory["id"],)
        )
        memory["emotions"] = [dict(row) for row in cursor.fetchall()]
        
        # Update last accessed time and access count
        cursor.execute(
            "UPDATE memories SET last_accessed = CURRENT_TIMESTAMP, access_count = access_count + 1 WHERE id = ?",
            (memory["id"],)
        )
        
        conn.commit()
        conn.close()
        
        return memory
    
    def get_short_term_memory(self) -> List[Dict]:
        """
        Get all memories in short-term memory.
        
        Returns:
            List of short-term memories
        """
        return self.short_term_memory
    
    def clear_short_term_memory(self):
        """Clear all short-term memories."""
        self.short_term_memory = []
