# MoodMotivBot - AI Companion

## Project Overview
A conversational AI chatbot built with LangGraph that provides personalized emotional support and motivation based on mood detection.

## Key Features Implemented
- **Mood Detection**: Uses LLM to analyze 7 emotional states with intensity levels
- **Intent Classification**: Hybrid approach (keyword + LLM) for better accuracy
- **State Management**: LangGraph for complex conversation flows
- **Session Memory**: Tracks mood history, goals, and achievements
- **Multiple Interfaces**: CLI and REST API

## Technologies Used
- **LangGraph**: For state machine and conversation flow
- **Perplexity AI**: LLM for natural language understanding
- **FastAPI**: REST API backend
- **Pydantic**: Data validation

## Architecture Highlights
- Conditional routing based on mood + intent
- Crisis detection overrides normal flow
- Modular node design for different conversation types

## Setup & Run
```bash
pip install -r requirements.txt
python cli.py
```

## How It Works

### LangGraph Workflow
```
START → Intent Detection → Mood Analysis → 
Conditional Routing → [Motivation/Support/Wellness/Celebration] → 
Response → END
```

## Scenarios

1. **Motivation**: "I need motivation for my workout"
2. **Stress**: "I'm feeling so stressed out"
3. **Crisis**: "I can't handle this anymore"
4. **Breathing**: "Teach me a breathing exercise"
5. **Celebration**: "I just finished my project!"
6. **Daily Goal**: "Set my daily intention"


---
**Built with ❤️ for ELV-781 - Coversational AI learning and mental wellness support**
