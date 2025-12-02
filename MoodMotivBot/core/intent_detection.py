"""
Intent classification for MoodMotivBot
Uses hybrid approach: keyword matching + LLM fallback
"""
import json
import re
from typing import Dict, Any, Optional
from core.llm import get_llm
from config import ALL_INTENTS

# Intent keyword mappings for fast detection
INTENT_KEYWORDS = {
    # Motivation intents
    "get_motivation": ["motivate", "inspire", "motivation", "pump me up", "need energy"],
    "set_goals": ["goal", "want to achieve", "working on", "trying to"],
    "need_boost": ["boost", "pick me up", "need encouragement", "feeling unmotivated"],
    "daily_intention": ["today", "this morning", "start my day", "daily"],
    
    # Support intents
    "vent_feelings": ["vent", "need to talk", "let me tell you", "listen"],
    "seek_advice": ["advice", "what should i", "help me decide", "suggest"],
    "feeling_down": ["feeling down", "feel sad", "not good", "feeling low"],
    "stressed_out": ["stressed", "overwhelmed", "too much", "can't handle"],
    
    # Wellness intents
    "breathing_exercise": ["breathing", "breathe", "calm down", "anxiety"],
    "meditation": ["meditate", "meditation", "mindfulness", "center myself"],
    "energy_boost": ["tired", "exhausted", "need energy", "sleepy"],
    
    # Celebration intents
    "celebrate_win": ["celebrate", "accomplished", "did it", "success", "won", "achieved"],
    "share_success": ["proud", "excited about", "great news", "guess what"],
    "feeling_proud": ["proud of myself", "feel good about"],
    
    # General intents
    "greeting": ["hello", "hi", "hey", "good morning", "good evening", "what's up"],
    "smalltalk": ["how are you", "what's new", "tell me about"],
    "lighten_mood": ["joke", "funny", "cheer me up", "make me laugh"],
    "exit": ["bye", "goodbye", "see you", "exit", "quit", "done"]
}

# LLM-based intent classifier (fallback)
INTENT_SYSTEM_PROMPT = f"""
You are an intent classifier for an emotional support and motivation chatbot.

Given a user message, classify it into ONE of these intents:

MOTIVATION:
- get_motivation: User wants motivational content
- set_goals: User wants to set or discuss goals
- need_boost: User needs an emergency motivation boost
- daily_intention: User wants to set daily intentions

SUPPORT:
- vent_feelings: User wants to express feelings/vent
- seek_advice: User wants advice on a problem
- feeling_down: User is feeling sad or down
- stressed_out: User is stressed or overwhelmed

WELLNESS:
- breathing_exercise: User wants breathing/calming exercise
- meditation: User wants meditation guidance
- energy_boost: User is tired and needs energy

CELEBRATION:
- celebrate_win: User accomplished something
- share_success: User wants to share good news
- feeling_proud: User is feeling proud of themselves

GENERAL:
- greeting: Greetings and hellos
- smalltalk: Casual conversation
- lighten_mood: User wants humor or distraction
- exit: User is saying goodbye

Return ONLY a valid JSON object:
{{
  "intent": "<one of the intents above>",
  "confidence": <float 0.0-1.0>
}}

No other text. Only JSON.
"""

_intent_llm = get_llm(INTENT_SYSTEM_PROMPT)

def safe_json_parse(text: str) -> Optional[Dict[str, Any]]:
    """Extract and parse JSON from text"""
    try:
        return json.loads(text)
    except:
        pass
    
    match = re.search(r'\{[^{}]*\}', text)
    if match:
        try:
            return json.loads(match.group(0))
        except:
            pass
    
    return None

def keyword_classify(message: str) -> Optional[str]:
    """
    Fast keyword-based intent classification.
    Returns intent string if found, None otherwise.
    """
    msg_lower = message.lower()
    
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(keyword in msg_lower for keyword in keywords):
            return intent
    
    return None

def llm_classify(message: str) -> Dict[str, Any]:
    """
    LLM-based intent classification (fallback).
    Returns dict with 'intent' and 'confidence'
    """
    try:
        response = _intent_llm(
            f'User message: "{message}"',
            temperature=0.1,
            max_output_tokens=100
        )
        
        parsed = safe_json_parse(response)
        if not parsed:
            return {"intent": "smalltalk", "confidence": 0.3}
        
        intent = parsed.get("intent", "smalltalk")
        confidence = float(parsed.get("confidence", 0.5))
        
        # Validate intent
        if intent not in ALL_INTENTS:
            intent = "smalltalk"
        
        return {"intent": intent, "confidence": confidence}
        
    except Exception as e:
        print(f"Intent classification error: {e}")
        return {"intent": "smalltalk", "confidence": 0.3}

def classify_intent(message: str) -> Dict[str, Any]:
    """
    Main intent classification function using hybrid approach.
    
    Args:
        message: User's input text
        
    Returns:
        Dict with 'intent' (str) and 'confidence' (float)
    """
    if not message or not message.strip():
        return {"intent": "smalltalk", "confidence": 0.5}
    
    # Try fast keyword matching first
    keyword_intent = keyword_classify(message)
    if keyword_intent:
        return {"intent": keyword_intent, "confidence": 0.9}
    
    # Fall back to LLM classification
    return llm_classify(message)
