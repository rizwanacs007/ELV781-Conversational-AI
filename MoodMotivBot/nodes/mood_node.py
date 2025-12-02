"""
Mood analysis and tracking nodes
"""
from state.companion_state import CompanionState
from core.mood_analyzer import analyze_mood
from memory.session_store import store
from config import CRISIS_THRESHOLD

def analyze_mood_node(state: CompanionState) -> CompanionState:
    """
    Analyze user's emotional state from their message.
    Updates state with mood, intensity, and crisis flags.
    """
    message = state.get("user_message", "")
    session_id = state.get("session_id", "")
    
    # Analyze mood using LLM
    mood_result = analyze_mood(message)
    
    state["detected_mood"] = mood_result["mood"]
    state["mood_intensity"] = mood_result["intensity"]
    state["is_crisis"] = mood_result["is_crisis"]
    state["needs_validation"] = mood_result["needs_support"]
    
    # Check for repeat user and mood changes
    if session_id:
        prev_mood = store.get_previous_mood(session_id)
        if prev_mood:
            state["previous_mood"] = prev_mood.get("mood")
            state["repeat_user"] = True
        
        # Store mood in session history
        store.append_mood(session_id, {
            "mood": mood_result["mood"],
            "intensity": mood_result["intensity"],
            "keywords": mood_result.get("keywords", [])
        })
    
    # Set crisis flag if intensity is very high
    if mood_result["intensity"] >= CRISIS_THRESHOLD:
        state["is_crisis"] = True
    
    print(f"[Mood] {mood_result['mood']} (intensity: {mood_result['intensity']}/10)")
    if state.get("is_crisis"):
        print("[Mood] ⚠️ Crisis detected - prioritizing support")
    
    return state
