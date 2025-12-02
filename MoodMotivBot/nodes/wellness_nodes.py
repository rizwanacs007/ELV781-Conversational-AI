"""
Wellness and self-care activity nodes
"""
from state.companion_state import CompanionState

def breathing_exercise_node(state: CompanionState) -> CompanionState:
    """
    Guide user through a calming breathing exercise.
    """
    intensity = state.get("mood_intensity", 5)
    
    # Choose exercise based on intensity
    if intensity >= 7:
        # High stress: Box breathing (most calming)
        exercise = """🫁 **Box Breathing Exercise**

This technique calms your nervous system in under 2 minutes.

**Instructions:**
1. Find a comfortable position
2. Close your eyes if you'd like

**Let's breathe together:**

• Breathe IN slowly through your nose... 1, 2, 3, 4
• HOLD your breath... 1, 2, 3, 4
• Breathe OUT slowly through your mouth... 1, 2, 3, 4
• HOLD empty... 1, 2, 3, 4

**Repeat this 4 times.**

When you're done, notice how you feel. Tell me if it helped!"""
    
    else:
        # Moderate stress: 4-7-8 breathing
        exercise = """🫁 **4-7-8 Breathing Exercise**

This is the "natural tranquilizer" for your nervous system.

**Instructions:**

• Breathe IN through your nose for **4 counts**
• HOLD your breath for **7 counts**
• Breathe OUT through your mouth for **8 counts**

**Repeat 3-4 times.**

The long exhale tells your body it's safe to relax.

Try it now, then let me know how you feel!"""
    
    state["response"] = exercise
    state["conversation_mode"] = "wellness"
    state["exercise_type"] = "breathing"
    state["follow_up_needed"] = True
    
    return state

def meditation_prompt_node(state: CompanionState) -> CompanionState:
    """
    Provide a short meditation prompt or mindfulness exercise.
    """
    meditation = """🧘 **2-Minute Mindfulness Reset**

Find a comfortable position and follow these steps:

**Minute 1: Body Scan**
- Close your eyes
- Notice your feet on the ground
- Feel your body in the chair
- Relax your shoulders
- Release your jaw

**Minute 2: Breath Awareness**
- Notice your natural breath
- Don't change it, just observe
- Count 10 breaths
- When thoughts come, gently return to breath

**Closing:**
- Take one deep breath
- Open your eyes slowly
- Notice how you feel now vs. 2 minutes ago

You just gave yourself the gift of presence. 💙

How do you feel?"""
    
    state["response"] = meditation
    state["conversation_mode"] = "wellness"
    state["exercise_type"] = "meditation"
    state["follow_up_needed"] = True
    
    return state

def energy_boost_node(state: CompanionState) -> CompanionState:
    """
    Provide energy-boosting techniques when user is tired.
    """
    energy_tips = """⚡ **Quick Energy Boosters** (No Coffee Required!)

**Physical:**
1. 🚰 **Drink cold water** - Dehydration = fatigue
2. 💪 **10 jumping jacks** - Gets blood flowing
3. 🌞 **Get sunlight/bright light** - 2 minutes minimum
4. 🙆 **Stretch arms overhead** - Opens up your breathing

**Mental:**
5. 🧊 **Cold water on face** - Instant alertness
6. 🎵 **Upbeat music** - 1 high-energy song
7. 🌬️ **Power breath**: 20 quick breaths, then 1 deep breath

**Quick:**
8. ⏱️ **5-minute walk** - Beats energy drink

**Reality Check:**
- Are you actually tired, or just avoiding something?
- Have you eaten in the last 3 hours?
- Did you sleep enough last night?

Pick ONE from above and try it now. Which will it be?"""
    
    state["response"] = energy_tips
    state["conversation_mode"] = "wellness"
    state["suggested_actions"] = [
        "Drink water + 10 jumping jacks",
        "2-minute sunlight break",
        "One high-energy song",
        "Quick walk"
    ]
    
    return state

def grounding_exercise_node(state: CompanionState) -> CompanionState:
    """
    5-4-3-2-1 grounding technique for anxiety/overwhelm.
    """
    grounding = """🌍 **5-4-3-2-1 Grounding Exercise**

When your mind is racing, this brings you back to the present moment.

**Right now, notice:**

**5 things you can SEE**
(Look around—describe them in detail)

**4 things you can TOUCH**
(Texture of your clothes, chair, phone, etc.)

**3 things you can HEAR**
(Even subtle sounds count)

**2 things you can SMELL**
(Or think of 2 favorite smells)

**1 thing you can TASTE**
(Or think of your favorite taste)

Take your time with each one. This isn't a race.

By the time you're done, your nervous system should feel calmer. 💙

Ready to try it?"""
    
    state["response"] = grounding
    state["conversation_mode"] = "wellness"
    state["exercise_type"] = "grounding"
    
    return state
