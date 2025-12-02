"""
Mood analysis using LLM
Detects emotional state, intensity, and support needs from user messages
"""
import json
import re
from typing import Dict, Any, Optional
from core.llm import get_llm

# System prompt for mood detection
MOOD_SYSTEM_PROMPT = """
You are an empathetic AI mood analyzer. Your job is to understand the user's emotional state from their message.

Analyze the message and return ONLY a valid JSON object with these exact keys:
{
  "mood": "<one of: happy, stressed, sad, angry, neutral, excited, anxious>",
  "intensity": <integer 1-10, where 1=barely noticeable, 5=moderate, 10=overwhelming>,
  "keywords": ["word1", "word2", "word3"],
  "needs_support": <true if user seems to need emotional support, false otherwise>,
  "is_crisis": <true if intensity is very high (9-10) and mood is negative, false otherwise>
}

Guidelines:
- "stressed" = overwhelmed, pressured, anxious about tasks/responsibilities
- "anxious" = worried, fearful, nervous about future events
- "sad" = down, disappointed, lonely, grieving
- "angry" = frustrated, irritated, upset, resentful, using curse words, expressing rage
- "happy" = content, joyful, satisfied, grateful
- "excited" = enthusiastic, energized, looking forward to something
- "neutral" = calm, neither particularly positive nor negative

IMPORTANT: If the message contains curse words (hell, damn, etc.) or strong frustration ("why the hell", "sick of this"), classify as "angry", NOT neutral!

Intensity examples:
- 1-3: Mild (e.g., "a bit tired", "slightly annoyed")
- 4-6: Moderate (e.g., "feeling stressed", "pretty happy")
- 7-9: Strong (e.g., "really overwhelmed", "very upset")
- 10: Extreme (e.g., "can't handle this anymore", "completely lost")

Return ONLY the JSON, no other text.
"""

_mood_llm = get_llm(MOOD_SYSTEM_PROMPT)

def safe_json_parse(text: str) -> Optional[Dict[str, Any]]:
    """Try to extract and parse JSON from LLM response"""
    # Try direct parse first
    try:
        return json.loads(text)
    except:
        pass
    
    # Try to find JSON object in text
    match = re.search(r'\{[^{}]*\}', text)
    if match:
        try:
            return json.loads(match.group(0))
        except:
            pass
    
    return None

def analyze_mood(message: str) -> Dict[str, Any]:
    """
    Analyze emotional state from user message.
    
    Args:
        message: User's text input
        
    Returns:
        Dict with mood, intensity, keywords, needs_support, is_crisis
        Falls back to neutral mood if parsing fails
    """
    if not message or not message.strip():
        return {
            "mood": "neutral",
            "intensity": 5,
            "keywords": [],
            "needs_support": False,
            "is_crisis": False
        }
    
    # Quick keyword-based mood hints (improves accuracy)
    message_lower = message.lower()
    mood_hint = None
    
    # Angry indicators
    if any(word in message_lower for word in ["hell", "damn", "fuck", "shit", "pissed", "furious", "enraged"]):
        mood_hint = "angry"
    elif any(phrase in message_lower for phrase in ["fed up", "sick of", "can't stand", "hate when", "annoyed"]):
        mood_hint = "angry"
    # Stressed indicators  
    elif any(word in message_lower for word in ["overwhelmed", "stressed", "pressure", "can't handle", "too much"]):
        mood_hint = "stressed"
    # Sad indicators
    elif any(word in message_lower for word in ["depressed", "hopeless", "worthless", "alone", "lonely", "cry"]):
        mood_hint = "sad"
    # Anxious indicators
    elif any(word in message_lower for word in ["anxious", "worried", "nervous", "panic", "fear"]):
        mood_hint = "anxious"
    
    try:
        # Call LLM for mood analysis
        response = _mood_llm(
            f"Message: \"{message}\"",
            temperature=0.2,  # Low temperature for consistency
            max_output_tokens=150
        )
        
        # Parse JSON response
        parsed = safe_json_parse(response)
        if not parsed:
            print(f"Failed to parse mood response: {response}")
            return default_mood_response()
        
        # Validate and sanitize response
        mood = parsed.get("mood", "neutral")
        if mood not in ["happy", "stressed", "sad", "angry", "neutral", "excited", "anxious"]:
            mood = "neutral"
        
        # Override with keyword hint if LLM got it wrong (improves accuracy)
        if mood_hint and mood == "neutral":
            mood = mood_hint
            print(f"[Mood Override] Keyword detection overrode neutral → {mood_hint}")
        
        intensity = int(parsed.get("intensity", 5))
        intensity = max(1, min(10, intensity))  # Clamp to 1-10
        
        return {
            "mood": mood,
            "intensity": intensity,
            "keywords": parsed.get("keywords", []),
            "needs_support": bool(parsed.get("needs_support", False)),
            "is_crisis": bool(parsed.get("is_crisis", False))
        }
        
    except Exception as e:
        print(f"Mood analysis error: {e}")
        return default_mood_response()

def default_mood_response() -> Dict[str, Any]:
    """Fallback mood response when analysis fails"""
    return {
        "mood": "neutral",
        "intensity": 5,
        "keywords": [],
        "needs_support": False,
        "is_crisis": False
    }

def keyword_mood_detection(message: str) -> str:
    """
    Fast keyword-based mood detection (fallback/supplement to LLM).
    Returns mood string or "unknown"
    """
    msg_lower = message.lower()
    
    # Quick keyword matching
    stress_words = ["stressed", "overwhelmed", "pressure", "anxious", "worried", "can't handle"]
    sad_words = ["sad", "down", "depressed", "lonely", "disappointed", "hopeless"]
    angry_words = ["angry", "frustrated", "pissed", "annoyed", "irritated", "mad"]
    happy_words = ["happy", "great", "awesome", "excited", "wonderful", "fantastic", "love"]
    
    if any(word in msg_lower for word in stress_words):
        return "stressed"
    elif any(word in msg_lower for word in sad_words):
        return "sad"
    elif any(word in msg_lower for word in angry_words):
        return "angry"
    elif any(word in msg_lower for word in happy_words):
        return "happy"
    
    return "unknown"
