"""
Motivation-related nodes for generating motivational content
"""
from state.companion_state import CompanionState
from core.motivation_generator import (
    generate_motivation, 
    generate_daily_affirmation,
    generate_mini_goal
)
from memory.session_store import store
import re

def extract_motivation_context(state: CompanionState) -> CompanionState:
    """
    Extract what the user wants motivation for.
    Looks for life area, goals, specific challenges.
    """
    message = state.get("user_message", "").lower()
    slots = state.get("slots", {})
    
    # Extract life area from message
    area_keywords = {
        "career": ["work", "job", "career", "professional"],
        "fitness": ["workout", "exercise", "gym", "fitness", "health"],
        "relationships": ["relationship", "partner", "friend", "family"],
        "creativity": ["creative", "art", "music", "writing", "design"],
        "finances": ["money", "saving", "budget", "financial"],
        "education": ["study", "learning", "school", "course", "exam"]
    }
    
    detected_area = "general"
    for area, keywords in area_keywords.items():
        if any(kw in message for kw in keywords):
            detected_area = area
            break
    
    state["life_area"] = slots.get("life_area", detected_area)
    
    # Extract any specific goal mentioned
    goal_match = re.search(r"(want to|trying to|working on|goal is) (.+?)(?:\.|$)", message)
    if goal_match:
        slots["goal"] = goal_match.group(2).strip()
    
    state["slots"] = slots
    
    return state

def generate_motivation_node(state: CompanionState) -> CompanionState:
    """
    Generate personalized motivational message.
    """
    life_area = state.get("life_area", "general")
    mood = state.get("detected_mood", "neutral")
    style = state.get("motivation_style", "encouraging")
    goal = state.get("slots", {}).get("goal", "")
    
    print(f"[Motivation] Generating {style} motivation for {life_area}")
    
    # Generate motivation
    message = generate_motivation(
        life_area=life_area,
        style=style,
        mood=mood,
        goal=goal
    )
    
    state["response"] = message
    state["conversation_mode"] = "motivate"
    
    # Add suggested actions
    state["suggested_actions"] = [
        "Set a small goal for today",
        "Share your progress later",
        "Ask for a different motivation style"
    ]
    
    return state

def set_daily_intention_node(state: CompanionState) -> CompanionState:
    """
    Help user set daily intention with affirmation and mini-goal.
    """
    life_area = state.get("life_area", "general")
    
    # Generate affirmation
    affirmation = generate_daily_affirmation(life_area)
    
    # Generate mini-goal
    mini_goal = generate_mini_goal(life_area, state.get("user_message", ""))
    
    response = f"""🌅 **Daily Intention Set**

**Affirmation:** {affirmation}

**Mini-Goal for Today:** {mini_goal}

Remember: Small consistent actions lead to big transformations. You've got this! 💪
"""
    
    state["response"] = response
    state["conversation_mode"] = "motivate"
    
    # Store goal in session
    session_id = state.get("session_id", "")
    if session_id:
        store.add_goal(session_id, life_area, mini_goal)
    
    return state

def emergency_boost_node(state: CompanionState) -> CompanionState:
    """
    Quick motivation boost when user needs immediate encouragement.
    """
    mood = state.get("detected_mood", "neutral")
    
    # Emergency boosts are always tough-love or highly encouraging
    if mood in ["sad", "stressed"]:
        style = "gentle"
    else:
        style = "tough-love"
    
    message = generate_motivation(
        life_area="general",
        style=style,
        mood=mood,
        goal="overcome current challenge"
    )
    
    state["response"] = f"⚡ **Quick Boost**\n\n{message}\n\nYou can do hard things. This is just one moment."
    state["conversation_mode"] = "motivate"
    
    return state
