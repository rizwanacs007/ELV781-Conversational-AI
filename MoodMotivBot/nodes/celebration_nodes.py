"""
Celebration and achievement acknowledgment nodes
"""
from state.companion_state import CompanionState
from core.motivation_generator import celebrate_win
from memory.session_store import store
import re

def extract_achievement(message: str) -> str:
    """Extract what the user accomplished from their message"""
    patterns = [
        r"(?:i |i've |i just |finally )?(?:did|finished|completed|accomplished|achieved|won|succeeded|got) (.+?)(?:\.|!|$)",
        r"(?:i |i've )?(.+?)(?:\.|!|$)"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, message.lower())
        if match:
            return match.group(1).strip()
    
    return "something awesome"

def celebrate_win_node(state: CompanionState) -> CompanionState:
    """
    Celebrate user's achievement with enthusiasm.
    """
    message = state.get("user_message", "")
    mood = state.get("detected_mood", "neutral")
    
    # Extract what they accomplished
    achievement = extract_achievement(message)
    
    # Determine enthusiasm level based on mood
    if mood in ["excited", "happy"]:
        enthusiasm = 8
    elif mood == "proud":
        enthusiasm = 9
    else:
        enthusiasm = 7
    
    # Generate celebration message
    celebration = celebrate_win(achievement, enthusiasm)
    
    state["response"] = f"🎉 {celebration}"
    state["conversation_mode"] = "celebrate"
    
    # Store the win
    session_id = state.get("session_id", "")
    if session_id:
        store.add_win(session_id, achievement)
    
    # Add follow-up
    state["quick_replies"] = [
        "Thanks!",
        "What should I tackle next?",
        "Tell me about celebrating wins"
    ]
    
    return state

def acknowledge_success_node(state: CompanionState) -> CompanionState:
    """
    Acknowledge user sharing good news or feeling proud.
    """
    message = state.get("user_message", "")
    
    responses = [
        "That's fantastic! Tell me more about it!",
        "I love hearing this! What made it happen?",
        "Yes! This is what progress looks like. How does it feel?",
        "This is worth celebrating! What's next?",
        "That's the energy! Keep this momentum going!"
    ]
    
    import random
    response = random.choice(responses)
    
    state["response"] = response
    state["conversation_mode"] = "celebrate"
    state["follow_up_needed"] = True
    
    return state

def reflect_on_wins_node(state: CompanionState) -> CompanionState:
    """
    Help user reflect on their wins from the session.
    """
    session_id = state.get("session_id", "")
    
    if not session_id:
        state["response"] = "Every small step counts. What's one thing you're proud of today?"
        return state
    
    wins = store.get_wins(session_id)
    
    if not wins:
        state["response"] = """💭 **Reflection Time**

You haven't shared any wins with me yet, but I bet you've accomplished something today.

Even small things count:
- Got out of bed
- Drank water
- Showed up for this conversation
- Tried something new

What's one thing you're proud of today, no matter how small?"""
    else:
        wins_list = "\n".join(f"✅ {w['achievement']}" for w in wins[-5:])
        state["response"] = f"""🏆 **Your Wins This Session**

{wins_list}

Look at what you've accomplished! Each of these matters.

What's one more thing you can add to this list today?"""
    
    state["conversation_mode"] = "celebrate"
    
    return state
