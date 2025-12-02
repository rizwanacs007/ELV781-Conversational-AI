"""
General conversation nodes (greetings, smalltalk, etc.)
"""
from state.companion_state import CompanionState
from memory.session_store import store
from core.llm import get_llm
import random

def greeting_node(state: CompanionState) -> CompanionState:
    """
    Respond to user greetings.
    """
    session_id = state.get("session_id", "")
    is_returning = store.session_exists(session_id) if session_id else False
    
    if is_returning:
        greetings = [
            "Welcome back! How are you feeling today?",
            "Hey there! Good to see you again. What's on your mind?",
            "Hi! Ready to tackle the day together?",
            "Hello! What can I help you with today?"
        ]
    else:
        greetings = [
            "Hi! I'm here to support you with motivation, mood support, or just to listen. What brings you here today?",
            "Hey! I'm your companion for motivation and emotional support. What's on your mind?",
            "Hello! Whether you need a boost, want to vent, or just chat—I'm here. How can I help?",
            "Hi there! I'm here to help with motivation, stress, goal-setting, or anything else. What do you need?"
        ]
    
    state["response"] = random.choice(greetings)
    state["conversation_mode"] = "general"
    
    state["quick_replies"] = [
        "I need motivation",
        "I'm feeling stressed",
        "I want to set a goal",
        "Just saying hi"
    ]
    
    return state

def smalltalk_node(state: CompanionState) -> CompanionState:
    """
    Handle casual conversation and smalltalk.
    """
    message = state.get("user_message", "")
    
    prompt = f"""
The user is making casual conversation: "{message}"

Respond in a warm, friendly way that:
- Engages with what they said
- Keeps it conversational and natural
- Subtly guides toward how you can help them
- Stays under 50 words
- Shows personality

Generate the response:
"""
    
    llm = get_llm()
    response = llm(prompt, temperature=0.7, max_output_tokens=100)
    
    state["response"] = response
    state["conversation_mode"] = "general"
    
    return state

def lighten_mood_node(state: CompanionState) -> CompanionState:
    """
    Provide humor or distraction when user wants to lighten up.
    """
    jokes_and_tips = [
        {
            "type": "perspective",
            "content": "Remember: You're not a mess. You're a deeply feeling person in a messy world. There's a difference. 💙"
        },
        {
            "type": "joke",
            "content": "Why did the motivation speaker bring a ladder to the talk?\n\nBecause they wanted to help people reach new heights! 😄"
        },
        {
            "type": "truth",
            "content": "Fun fact: The word 'motivation' comes from 'motive' which means 'causing motion.' You don't need to feel motivated to start. Start first, motivation follows. ✨"
        },
        {
            "type": "silly",
            "content": "Stressed spelled backwards is desserts. Coincidence? I think not. 🍰"
        },
        {
            "type": "wisdom",
            "content": "Your vibe attracts your tribe, but also, sometimes your tribe is just you hyping yourself up in the mirror. And that's beautiful. 🪞"
        }
    ]
    
    selected = random.choice(jokes_and_tips)
    
    state["response"] = f"🌈 **Mood Lightener**\n\n{selected['content']}\n\nFeeling better?"
    state["conversation_mode"] = "general"
    
    state["quick_replies"] = [
        "Yes, thanks!",
        "Tell me another",
        "I need something more serious"
    ]
    
    return state

def exit_node(state: CompanionState) -> CompanionState:
    """
    Graceful goodbye when user exits.
    """
    mood = state.get("detected_mood", "neutral")
    
    # Tailor goodbye to mood
    if mood in ["sad", "stressed", "anxious"]:
        goodbye = """Take care of yourself. Remember:
        
- You're stronger than you think
- Tomorrow is a new day
- You don't have to be perfect
- It's okay to ask for help

I'm here whenever you need me. 💙"""
    
    elif mood in ["happy", "excited"]:
        goodbye = "Keep that positive energy going! You're doing amazing. See you next time! ✨"
    
    else:
        goodbyes = [
            "Take care! Remember, I'm here whenever you need me. 💙",
            "See you later! Keep being awesome! ✨",
            "Goodbye! Come back anytime you need support or motivation. 🌟",
            "Until next time! You've got this. 💪"
        ]
        goodbye = random.choice(goodbyes)
    
    state["response"] = goodbye
    state["conversation_mode"] = "general"
    
    return state

def confused_node(state: CompanionState) -> CompanionState:
    """
    Handle when bot doesn't understand user's intent.
    """
    clarifications = [
        "I'm not quite sure I understood. Are you looking for motivation, support, or something else?",
        "Could you tell me more? I can help with motivation, stress support, goal-setting, or just listening.",
        "I want to help, but I'm not sure what you need. Tell me more about what's going on?",
        "Hmm, I didn't quite catch that. What would be most helpful for you right now?"
    ]
    
    state["response"] = random.choice(clarifications)
    state["conversation_mode"] = "general"
    
    state["quick_replies"] = [
        "I need motivation",
        "I'm stressed",
        "Just want to talk",
        "Set a goal"
    ]
    
    return state
