"""
In-memory session storage for conversation state
Stores mood history, goals, and conversation context per session
"""
from typing import Dict, Any, List
from collections import defaultdict
from datetime import datetime

class SessionStore:
    """
    Simple in-memory storage for session data.
    In production, you'd use Redis, PostgreSQL, or similar.
    """
    
    def __init__(self):
        self._store: Dict[str, Dict[str, Any]] = defaultdict(dict)
    
    def get(self, session_id: str) -> Dict[str, Any]:
        """
        Get all data for a session.
        Returns empty dict if session doesn't exist.
        """
        return self._store.get(session_id, {})
    
    def set(self, session_id: str, key: str, value: Any) -> None:
        """Set a specific key-value pair for a session"""
        if session_id not in self._store:
            self._store[session_id] = {}
        self._store[session_id][key] = value
    
    def get_value(self, session_id: str, key: str, default: Any = None) -> Any:
        """Get a specific value from session"""
        return self._store.get(session_id, {}).get(key, default)
    
    def append_mood(self, session_id: str, mood_data: Dict[str, Any]) -> None:
        """
        Add mood entry to session's mood history.
        
        Args:
            session_id: Session identifier
            mood_data: Dict with mood, intensity, timestamp, etc.
        """
        if "mood_history" not in self._store[session_id]:
            self._store[session_id]["mood_history"] = []
        
        # Add timestamp if not present
        if "timestamp" not in mood_data:
            mood_data["timestamp"] = datetime.now().isoformat()
        
        self._store[session_id]["mood_history"].append(mood_data)
    
    def get_mood_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Get all mood entries for a session"""
        return self._store.get(session_id, {}).get("mood_history", [])
    
    def append_message(self, session_id: str, role: str, content: str) -> None:
        """
        Add message to conversation history.
        
        Args:
            role: 'user' or 'assistant'
            content: Message text
        """
        if "conversation_history" not in self._store[session_id]:
            self._store[session_id]["conversation_history"] = []
        
        self._store[session_id]["conversation_history"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def get_conversation_history(self, session_id: str, limit: int = None) -> List[Dict[str, Any]]:
        """
        Get conversation history for a session.
        
        Args:
            limit: Optional limit on number of messages to return (most recent)
        """
        history = self._store.get(session_id, {}).get("conversation_history", [])
        if limit:
            return history[-limit:]
        return history
    
    def add_goal(self, session_id: str, area: str, goal: str) -> None:
        """Add or update a goal for a specific life area"""
        if "goals" not in self._store[session_id]:
            self._store[session_id]["goals"] = {}
        
        self._store[session_id]["goals"][area] = {
            "goal": goal,
            "set_at": datetime.now().isoformat()
        }
    
    def get_goals(self, session_id: str) -> Dict[str, Any]:
        """Get all goals for a session"""
        return self._store.get(session_id, {}).get("goals", {})
    
    def add_win(self, session_id: str, achievement: str) -> None:
        """Record a user achievement"""
        if "wins" not in self._store[session_id]:
            self._store[session_id]["wins"] = []
        
        self._store[session_id]["wins"].append({
            "achievement": achievement,
            "timestamp": datetime.now().isoformat()
        })
    
    def get_wins(self, session_id: str) -> List[Dict[str, Any]]:
        """Get all recorded wins for a session"""
        return self._store.get(session_id, {}).get("wins", [])
    
    def get_previous_mood(self, session_id: str) -> Dict[str, Any]:
        """Get the most recent mood entry (before current one)"""
        history = self.get_mood_history(session_id)
        if len(history) >= 1:
            return history[-1]
        return {}
    
    def session_exists(self, session_id: str) -> bool:
        """Check if session has any data"""
        return session_id in self._store and bool(self._store[session_id])
    
    def clear_session(self, session_id: str) -> None:
        """Delete all data for a session"""
        if session_id in self._store:
            del self._store[session_id]
    
    def get_all_sessions(self) -> List[str]:
        """Get list of all active session IDs"""
        return list(self._store.keys())

# Global singleton instance
store = SessionStore()
