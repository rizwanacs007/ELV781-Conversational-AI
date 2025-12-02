"""
Main LangGraph workflow for MoodMotivBot
Connects all nodes and defines conversation flow logic
"""
from langgraph.graph import StateGraph, START, END
from state.companion_state import CompanionState
from config import (
    MOTIVATION_INTENTS, SUPPORT_INTENTS, WELLNESS_INTENTS,
    CELEBRATION_INTENTS, GENERAL_INTENTS
)

# Import all nodes
from nodes.intent_node import detect_intent_node
from nodes.mood_node import analyze_mood_node
from nodes.motivation_nodes import (
    extract_motivation_context,
    generate_motivation_node,
    set_daily_intention_node,
    emergency_boost_node
)
from nodes.support_nodes import (
    empathize_node,
    active_listen_node,
    provide_advice_node,
    suggest_coping_strategies_node
)
from nodes.wellness_nodes import (
    breathing_exercise_node,
    meditation_prompt_node,
    energy_boost_node,
    grounding_exercise_node
)
from nodes.celebration_nodes import (
    celebrate_win_node,
    acknowledge_success_node,
    reflect_on_wins_node
)
from nodes.general_nodes import (
    greeting_node,
    smalltalk_node,
    lighten_mood_node,
    exit_node,
    confused_node
)

def create_companion_workflow():
    """
    Creates and returns the compiled LangGraph workflow.
    
    Flow Overview:
    1. Detect intent
    2. Analyze mood
    3. Route based on intent + mood state
    4. Execute appropriate response node
    5. End
    """
    
    graph = StateGraph(CompanionState)
    
    # ADD NODES
    
    # Core analysis nodes
    graph.add_node("detect_intent", detect_intent_node)
    graph.add_node("analyze_mood", analyze_mood_node)
    
    # Motivation path nodes
    graph.add_node("extract_motivation_context", extract_motivation_context)
    graph.add_node("generate_motivation", generate_motivation_node)
    graph.add_node("daily_intention", set_daily_intention_node)
    graph.add_node("emergency_boost", emergency_boost_node)
    
    # Support path nodes
    graph.add_node("empathize", empathize_node)
    graph.add_node("active_listen", active_listen_node)
    graph.add_node("provide_advice", provide_advice_node)
    graph.add_node("coping_strategies", suggest_coping_strategies_node)
    
    # Wellness nodes
    graph.add_node("breathing", breathing_exercise_node)
    graph.add_node("meditation", meditation_prompt_node)
    graph.add_node("energy_boost", energy_boost_node)
    graph.add_node("grounding", grounding_exercise_node)
    
    # Celebration nodes
    graph.add_node("celebrate", celebrate_win_node)
    graph.add_node("acknowledge_success", acknowledge_success_node)
    graph.add_node("reflect_wins", reflect_on_wins_node)
    
    # General nodes
    graph.add_node("greeting", greeting_node)
    graph.add_node("smalltalk", smalltalk_node)
    graph.add_node("lighten_mood", lighten_mood_node)
    graph.add_node("exit", exit_node)
    graph.add_node("confused", confused_node)
    
    # DEFINE FLOW
    
    # Entry: intent detection
    graph.add_edge(START, "detect_intent")
    
    # After intent, analyze mood
    graph.add_edge("detect_intent", "analyze_mood")
    
    # CRITICAL ROUTING: route based on intent and mood
    def route_after_mood(state: CompanionState) -> str:
        """
        Main routing logic that determines conversation path.
        
        Priority:
        1. Crisis mode (high-intensity negative mood)
        2. Intent-based routing
        3. Fallback to confused
        """
        intent = state.get("intent", "")
        mood = state.get("detected_mood", "neutral")
        is_crisis = state.get("is_crisis", False)
        intensity = state.get("mood_intensity", 5)
        
        # PRIORITY 1: Crisis override (very high intensity negative mood)
        if is_crisis:
            print("[Routing] Crisis detected - routing to empathy first")
            return "empathize"
        
        # PRIORITY 2: Intent-based routing
        
        # Motivation intents
        if intent == "get_motivation":
            return "extract_motivation_context"
        elif intent == "daily_intention":
            return "daily_intention"
        elif intent == "need_boost":
            return "emergency_boost"
        elif intent == "set_goals":
            return "extract_motivation_context"
        
        # Support intents
        elif intent in ["vent_feelings", "feeling_down"]:
            # If mood is negative, empathize first
            if mood in ["sad", "stressed", "angry", "anxious"] and intensity >= 5:
                return "empathize"
            else:
                return "active_listen"
        elif intent == "seek_advice":
            return "provide_advice"
        elif intent == "stressed_out":
            return "coping_strategies"
        
        # Wellness intents
        elif intent == "breathing_exercise":
            return "breathing"
        elif intent == "meditation":
            return "meditation"
        elif intent == "energy_boost":
            return "energy_boost"
        
        # Celebration intents
        elif intent == "celebrate_win":
            return "celebrate"
        elif intent in ["share_success", "feeling_proud"]:
            return "acknowledge_success"
        
        # General intents
        elif intent == "greeting":
            return "greeting"
        elif intent == "smalltalk":
            return "smalltalk"
        elif intent == "lighten_mood":
            return "lighten_mood"
        elif intent == "exit":
            return "exit"
        
        # Fallback
        else:
            return "confused"
    
    # conditional routing from mood analysis
    graph.add_conditional_edges(
        "analyze_mood",
        route_after_mood,
        {
            # Motivation paths
            "extract_motivation_context": "extract_motivation_context",
            "generate_motivation": "generate_motivation",
            "daily_intention": "daily_intention",
            "emergency_boost": "emergency_boost",
            
            # Support paths
            "empathize": "empathize",
            "active_listen": "active_listen",
            "provide_advice": "provide_advice",
            "coping_strategies": "coping_strategies",
            
            # Wellness paths
            "breathing": "breathing",
            "meditation": "meditation",
            "energy_boost": "energy_boost",
            "grounding": "grounding",
            
            # Celebration paths
            "celebrate": "celebrate",
            "acknowledge_success": "acknowledge_success",
            "reflect_wins": "reflect_wins",
            
            # General paths
            "greeting": "greeting",
            "smalltalk": "smalltalk",
            "lighten_mood": "lighten_mood",
            "exit": "exit",
            "confused": "confused"
        }
    )
    
    # motivation context extraction to generation
    graph.add_edge("extract_motivation_context", "generate_motivation")
    
    # All terminal nodes connect to END
    terminal_nodes = [
        "generate_motivation", "daily_intention", "emergency_boost",
        "empathize", "active_listen", "provide_advice", "coping_strategies",
        "breathing", "meditation", "energy_boost", "grounding",
        "celebrate", "acknowledge_success", "reflect_wins",
        "greeting", "smalltalk", "lighten_mood", "exit", "confused"
    ]
    
    for node in terminal_nodes:
        graph.add_edge(node, END)
    
    # Compile and return
    print("[Workflow] Compiled successfully")
    return graph.compile()
