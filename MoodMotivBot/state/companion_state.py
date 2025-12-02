"""
State definition for MoodMotivBot conversations
This TypedDict defines all data that flows through the LangGraph workflow
"""
from typing import TypedDict, Literal, Optional, List, Dict, Any

# Define valid mood types
MoodType = Literal["happy", "stressed", "sad", "angry", "neutral", "excited", "anxious"]

# Define conversation modes
ConversationMode = Literal[
    "motivate",      # Generating motivational content
    "support",       # Providing emotional support
    "listen",        # Active listening mode
    "advise",        # Giving advice
    "celebrate",     # Celebrating wins
    "wellness",      # Breathing/meditation exercises
    "general"        # General chat
]

class CompanionState(TypedDict, total=False):
    """
    Complete state for a conversation with MoodMotivBot
    
    Fields marked as 'total=False' means they are all optional,
    allowing us to populate them progressively through the workflow
    """
    
    # Session Management
    session_id: str
    user_message: str
    
    # Intent & Understanding
    intent: str
    confidence: float  # 0.0 to 1.0
    
    # Mood Tracking
    detected_mood: MoodType
    mood_intensity: int  # 1-10 scale (1=very mild, 10=extreme)
    mood_history: List[Dict[str, Any]]  # Historical mood data for this session
    previous_mood: Optional[str]  # Track mood changes
    
    # Motivation Context
    goals: Dict[str, str]  # {area: goal_description}
    life_area: str  # career, fitness, relationships, etc.
    motivation_style: str  # encouraging, tough-love, gentle, etc.
    daily_wins: List[str]  # Accomplishments user shares
    
    # Conversation Management
    conversation_mode: ConversationMode
    follow_up_needed: bool  # Does bot need to ask follow-up questions?
    slots: Dict[str, Any]  # Extracted entities/information
    missing_slots: List[str]  # What info is still needed
    
    # Response Generation
    response: str  # Final message to user
    suggested_actions: List[str]  # Actionable next steps
    quick_replies: List[str]  # Suggested user responses (for UI)
    
    # Wellness Tools
    exercise_type: Optional[str]  # breathing, meditation, etc.
    exercise_duration: Optional[int]  # in seconds
    
    # Context flags
    is_crisis: bool  # High-intensity negative mood
    needs_validation: bool  # User needs empathy first
    repeat_user: bool  # Has mood history in session
