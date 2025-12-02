"""
Motivation message generation based on context
Generates personalized motivational content using LLM
"""
from typing import Dict, Any
from core.llm import get_llm

def generate_motivation(
    life_area: str = "general",
    style: str = "encouraging",
    mood: str = "neutral",
    goal: str = ""
) -> str:
    """
    Generate motivational message tailored to user's context.
    
    Args:
        life_area: career, fitness, relationships, etc.
        style: encouraging, tough-love, gentle, humor, stoic, spiritual
        mood: Current emotional state
        goal: Specific goal user mentioned (optional)
        
    Returns:
        Motivational message string
    """
    
    # Tone adjustment based on current mood
    tone_adjustments = {
        "sad": "be extra gentle and compassionate, acknowledge their feelings first",
        "stressed": "be calming yet empowering, help them feel capable",
        "angry": "be understanding of their frustration, then redirect to action",
        "anxious": "be reassuring and grounding, focus on small steps",
        "happy": "match their energy, celebrate with them",
        "excited": "amplify their enthusiasm, encourage momentum",
        "neutral": "be warm and encouraging"
    }
    
    tone_instruction = tone_adjustments.get(mood, "be encouraging")
    
    # Style-specific
    style_instructions = {
        "encouraging": "Be warm, supportive, and uplifting. Use phrases like 'You've got this' and 'I believe in you'.",
        "tough-love": "Be direct and challenging. Hold them accountable. Use phrases like 'Stop making excuses' and 'You know what you need to do'.",
        "gentle": "Be soft, patient, and understanding. Use phrases like 'Take your time' and 'Be kind to yourself'.",
        "humor": "Be light-hearted and playful. Use appropriate humor to lift spirits. Keep it positive.",
        "stoic": "Be philosophical and wisdom-based. Reference resilience, control, and rational thinking. Channel Marcus Aurelius or Seneca.",
        "spiritual": "Be mindful and soul-centered. Reference inner peace, purpose, and connection. Use holistic language."
    }
    
    style_guide = style_instructions.get(style, style_instructions["encouraging"])
    
    # Build prompt
    prompt = f"""
Generate a motivational message with these parameters:

Context:
- Life area: {life_area}
- Style: {style}
- User's current mood: {mood}
- Specific goal: {goal if goal else "Not specified"}

Instructions:
- {style_guide}
- {tone_instruction}
- Keep it under 80 words
- Make it actionable and personal
- End with a subtle call-to-action or question if appropriate
- Use one emoji maximum (optional)

Generate the motivational message now:
"""
    
    llm = get_llm()
    message = llm(prompt, temperature=0.7, max_output_tokens=200)
    
    return message.strip()


def generate_daily_affirmation(life_area: str = "general") -> str:
    """
    Generate a short daily affirmation.
    
    Args:
        life_area: Focus area for the affirmation
        
    Returns:
        Short affirmation statement
    """
    prompt = f"""
Generate a powerful daily affirmation for someone focused on {life_area}.

Requirements:
- Use "I am" or "I" statements
- Make it empowering and present-tense
- Keep it under 20 words
- Make it memorable and impactful

Example: "I am capable of achieving my goals through consistent action."

Generate the affirmation now:
"""
    
    llm = get_llm()
    affirmation = llm(prompt, temperature=0.8, max_output_tokens=50)
    
    return affirmation.strip()


def generate_mini_goal(life_area: str, context: str = "") -> str:
    """
    Generate a small, achievable goal for today.
    
    Args:
        life_area: Area of focus
        context: Additional context about user's situation
        
    Returns:
        Specific, actionable mini-goal
    """
    prompt = f"""
Create ONE small, achievable goal for today related to {life_area}.

Context: {context if context else "None provided"}

Requirements:
- Must be completable in under 30 minutes
- Must be specific and measurable
- Must be realistic and actionable
- Start with an action verb
- Keep it under 15 words

Example: "Write for 15 minutes without editing"

Generate the mini-goal now:
"""
    
    llm = get_llm()
    goal = llm(prompt, temperature=0.6, max_output_tokens=50)
    
    return goal.strip()


def celebrate_win(achievement: str, enthusiasm_level: int = 5) -> str:
    """
    Generate celebratory message for user's achievement.
    
    Args:
        achievement: What the user accomplished
        enthusiasm_level: 1-10, how enthusiastically to celebrate
        
    Returns:
        Celebration message
    """
    enthusiasm = "appropriate enthusiasm" if enthusiasm_level <= 5 else "HIGH ENERGY and excitement"
    
    prompt = f"""
The user just accomplished: "{achievement}"

Celebrate this win with {enthusiasm}!

Requirements:
- Acknowledge what they did specifically
- Express genuine excitement
- Mention why this matters
- Encourage them to keep going
- Use 1-2 celebratory emojis
- Keep it under 60 words

Generate the celebration message:
"""
    
    llm = get_llm()
    celebration = llm(prompt, temperature=0.8, max_output_tokens=150)
    
    return celebration.strip()
