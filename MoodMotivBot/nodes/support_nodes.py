"""
Emotional support and empathy nodes
"""
from state.companion_state import CompanionState
from core.llm import get_llm
import random

# Validation phrases by mood
VALIDATION_PHRASES = {
    "stressed": [
        "It's completely normal to feel overwhelmed sometimes. You're dealing with a lot.",
        "I hear you. Stress is exhausting, and you're handling more than you should have to.",
        "Take a breath. You don't have to solve everything right now."
    ],
    "sad": [
        "I'm here with you. It's okay to feel down—your feelings are valid.",
        "Some days are just harder than others, and that's okay. You're allowed to feel this way.",
        "Your sadness makes sense. Don't rush yourself to 'get over it'."
    ],
    "angry": [
        "Your frustration is completely valid given what you're dealing with.",
        "It's okay to be upset. Anger is information—it's telling you something matters.",
        "I understand why you're feeling this way. Let's work through it together."
    ],
    "anxious": [
        "Anxiety is tough, but you're not alone in this feeling.",
        "Your worries are real, and it makes sense you're feeling anxious about this.",
        "Take it one moment at a time. You don't have to have all the answers right now."
    ]
}

def empathize_node(state: CompanionState) -> CompanionState:
    """
    Provide emotional validation and empathy.
    first response for negative moods.
    """
    mood = state.get("detected_mood", "neutral")
    intensity = state.get("mood_intensity", 5)
    
    # Select appropriate validation
    if mood in VALIDATION_PHRASES:
        validation = random.choice(VALIDATION_PHRASES[mood])
    else:
        validation = "I'm here to listen. Tell me more about what's going on."
    
    # Add follow-up question
    follow_ups = {
        "stressed": "Would you like to talk through what's on your plate, or try a calming exercise?",
        "sad": "Would you like to talk about what's making you feel this way?",
        "angry": "What happened that's frustrating you?",
        "anxious": "What's worrying you most right now?"
    }
    
    follow_up = follow_ups.get(mood, "How can I support you right now?")
    
    state["response"] = f"{validation}\n\n{follow_up}"
    state["conversation_mode"] = "support"
    state["follow_up_needed"] = True
    
    # Suggest coping strategies
    state["quick_replies"] = [
        "Let me vent",
        "I need advice",
        "Breathing exercise",
        "Just listen"
    ]
    
    return state

def active_listen_node(state: CompanionState) -> CompanionState:
    """
    Active listening mode - acknowledge and encourage elaboration.
    Uses LLM to generate empathetic listening responses.
    """
    message = state.get("user_message", "")
    mood = state.get("detected_mood", "neutral")
    
    prompt = f"""
The user is sharing their feelings. Their mood is: {mood}

Their message: "{message}"

Generate an empathetic, active listening response that:
- Reflects back what they're feeling
- Validates their emotions
- Asks a gentle follow-up question to help them process
- Keeps it under 60 words
- Shows genuine care and understanding

Generate the response:
"""
    
    llm = get_llm()
    response = llm(prompt, temperature=0.6, max_output_tokens=150)
    
    state["response"] = response
    state["conversation_mode"] = "listen"
    state["follow_up_needed"] = True
    
    return state

def provide_advice_node(state: CompanionState) -> CompanionState:
    """
    Provide thoughtful advice when user explicitly asks for it.
    """
    message = state.get("user_message", "")
    mood = state.get("detected_mood", "neutral")
    
    prompt = f"""
The user is seeking advice. Their emotional state is: {mood}

Their situation: "{message}"

Provide thoughtful, actionable advice that:
- Acknowledges their situation
- Offers 2-3 specific, practical suggestions
- Is empowering, not prescriptive
- Encourages them to trust themselves
- Keeps it under 100 words

Generate the advice:
"""
    
    llm = get_llm()
    advice = llm(prompt, temperature=0.5, max_output_tokens=250)
    
    state["response"] = f"💭 **Here's my take:**\n\n{advice}\n\nWhat resonates with you?"
    state["conversation_mode"] = "advise"
    
    return state

def suggest_coping_strategies_node(state: CompanionState) -> CompanionState:
    """
    Suggest concrete coping strategies based on mood.
    """
    mood = state.get("detected_mood", "neutral")
    intensity = state.get("mood_intensity", 5)
    
    strategies = {
        "stressed": [
            "🫁 Try 2 minutes of box breathing (4-4-4-4 pattern)",
            "📝 Write down your top 3 priorities—ignore the rest for now",
            "🚶 Take a 5-minute walk outside",
            "💧 Drink water and do 3 shoulder rolls"
        ],
        "sad": [
            "💙 Allow yourself to feel this—don't force positivity",
            "📞 Reach out to someone you trust",
            "🎵 Listen to music that matches your mood, then gradually shift it",
            "📓 Journal 3 things you're grateful for (even tiny things)"
        ],
        "angry": [
            "🥊 Physical release: Push against a wall for 10 seconds, release, repeat",
            "📝 Write an angry letter you won't send—get it all out",
            "🧊 Hold ice cubes—the sensation helps reset your nervous system",
            "🗣️ Say your frustration out loud in a private space"
        ],
        "anxious": [
            "🧘 5-4-3-2-1 grounding: Name 5 things you see, 4 you hear, 3 you touch, 2 you smell, 1 you taste",
            "🫁 Breathing: Inhale 4 counts, hold 7, exhale 8 (calms nervous system)",
            "📱 Put your phone in another room for 20 minutes",
            "✍️ Write your worst-case scenario, then best-case, then most likely"
        ]
    }
    
    mood_strategies = strategies.get(mood, [
        "Take 5 deep breaths",
        "Step outside for fresh air",
        "Drink some water",
        "Check in with your body—are you hungry, tired, tense?"
    ])
    
    response = f"Here are some strategies that might help:\n\n"
    response += "\n".join(f"{i+1}. {s}" for i, s in enumerate(mood_strategies))
    response += "\n\nPick one that feels doable right now. You don't have to do them all."
    
    state["response"] = response
    state["conversation_mode"] = "support"
    state["suggested_actions"] = mood_strategies
    
    return state
