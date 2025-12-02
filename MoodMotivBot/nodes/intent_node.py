"""
Intent detection node for LangGraph workflow
"""
from state.companion_state import CompanionState
from core.intent_detection import classify_intent

def detect_intent_node(state: CompanionState) -> CompanionState:
    """
    Classify user's intent from their message.
    Updates state with intent and confidence.
    """
    message = state.get("user_message", "")
    
    result = classify_intent(message)
    
    state["intent"] = result["intent"]
    state["confidence"] = result["confidence"]
    
    print(f"[Intent] Detected: {result['intent']} (confidence: {result['confidence']:.2f})")
    
    return state
