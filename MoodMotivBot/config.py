"""
Configuration file for MoodMotivBot
Loads environment variables and defines constants
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
API_PROVIDER = os.getenv("API_PROVIDER", "openai")  
APP_DEBUG = os.getenv("APP_DEBUG", "false").lower() == "true"

# Motivation Styles
MOTIVATION_STYLES = [
    "encouraging",    # Warm, supportive, uplifting
    "tough-love",     # Direct, challenging, accountability-focused
    "gentle",         # Soft, compassionate, understanding
    "humor",          # Light-hearted, funny, playful
    "stoic",          # Philosophical, wisdom-based, rational
    "spiritual"       # Mindful, soul-centered, holistic
]

# Life Areas
LIFE_AREAS = [
    "career",
    "fitness",
    "relationships",
    "personal_growth",
    "creativity",
    "finances",
    "education",
    "general"
]

# Mood Thresholds
CRISIS_THRESHOLD = 8  
MILD_MOOD_THRESHOLD = 4  

# Intent Categories
MOTIVATION_INTENTS = ["get_motivation", "set_goals", "need_boost", "daily_intention"]
SUPPORT_INTENTS = ["vent_feelings", "seek_advice", "feeling_down", "stressed_out"]
WELLNESS_INTENTS = ["breathing_exercise", "meditation", "energy_boost"]
CELEBRATION_INTENTS = ["celebrate_win", "share_success", "feeling_proud"]
GENERAL_INTENTS = ["greeting", "smalltalk", "lighten_mood", "exit"]

ALL_INTENTS = (
    MOTIVATION_INTENTS + 
    SUPPORT_INTENTS + 
    WELLNESS_INTENTS + 
    CELEBRATION_INTENTS + 
    GENERAL_INTENTS
)
