# FastAPI app for MoodMotivBot
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import uuid

from graph.companion_flow import create_companion_workflow
from memory.session_store import store
from state.companion_state import CompanionState
from config import APP_DEBUG

# Initialize FastAPI app
app = FastAPI(
    title="MoodMotivBot API",
    description="AI companion for motivation and emotional support",
    version="1.0.0"
)

# Enable CORS for web clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize workflow on startup
workflow = None

@app.on_event("startup")
async def startup_event():
    global workflow
    print("Initializing MoodMotivBot workflow...")
    workflow = create_companion_workflow()
    print("✅ Workflow ready!")

# ============ REQUEST/RESPONSE MODELS ============

class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    session_id: Optional[str] = None
    message: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "user-123",
                "message": "I need motivation for my workout today"
            }
        }

class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    session_id: str
    intent: str
    detected_mood: str
    mood_intensity: int
    response: str
    suggested_actions: Optional[List[str]] = []
    quick_replies: Optional[List[str]] = []
    conversation_mode: Optional[str] = None
    is_crisis: bool = False

class SessionInfo(BaseModel):
    """Session information model"""
    session_id: str
    total_messages: int
    mood_history_count: int
    goals_count: int
    wins_count: int
    latest_mood: Optional[Dict[str, Any]] = None

# ============ ENDPOINTS ============

@app.get("/")
async def root():
    return {
        "service": "MoodMotivBot API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "chat": "/chat",
            "session": "/session/{session_id}",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "workflow_initialized": workflow is not None,
        "debug_mode": APP_DEBUG
    }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint.
    
    Processes user message and returns bot response with mood analysis.
    """
    if not workflow:
        raise HTTPException(status_code=500, detail="Workflow not initialized")
    
    # Generate or use provided session ID
    session_id = request.session_id or f"web-{uuid.uuid4().hex[:8]}"
    
    # Check if new session for welcome message
    is_new_session = not store.session_exists(session_id)
    
    # Store user message
    store.append_message(session_id, "user", request.message)
    
    # Build state
    state: CompanionState = {
        "session_id": session_id,
        "user_message": request.message,
        "slots": {},
        "goals": store.get_goals(session_id)
    }
    
    try:
        # Run workflow
        result = workflow.invoke(state)
        
        # Store assistant response
        response_text = result.get("response", "")
        
        # Add welcome message for new sessions
        if is_new_session:
            welcome = "Hi! I'm MoodMotiv, your friend. How are you feeling today? 💙\n\n"
            response_text = welcome + response_text
        
        store.append_message(session_id, "assistant", response_text)
        
        # Build response
        return ChatResponse(
            session_id=session_id,
            intent=result.get("intent", "unknown"),
            detected_mood=result.get("detected_mood", "neutral"),
            mood_intensity=result.get("mood_intensity", 5),
            response=response_text,
            suggested_actions=result.get("suggested_actions", []),
            quick_replies=result.get("quick_replies", []),
            conversation_mode=result.get("conversation_mode", "general"),
            is_crisis=result.get("is_crisis", False)
        )
        
    except Exception as e:
        print(f"Error processing chat: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

@app.get("/session/{session_id}", response_model=SessionInfo)
async def get_session_info(session_id: str):
    """
    Get information about a session.
    
    Returns conversation history stats, mood tracking, goals, and wins.
    """
    if not store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    
    conversation_history = store.get_conversation_history(session_id)
    mood_history = store.get_mood_history(session_id)
    goals = store.get_goals(session_id)
    wins = store.get_wins(session_id)
    
    latest_mood = mood_history[-1] if mood_history else None
    
    return SessionInfo(
        session_id=session_id,
        total_messages=len(conversation_history),
        mood_history_count=len(mood_history),
        goals_count=len(goals),
        wins_count=len(wins),
        latest_mood=latest_mood
    )

@app.get("/session/{session_id}/history")
async def get_conversation_history(session_id: str, limit: int = 20):
    """Get conversation history for a session"""
    if not store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    
    history = store.get_conversation_history(session_id, limit=limit)
    return {"session_id": session_id, "history": history}

@app.get("/session/{session_id}/moods")
async def get_mood_history(session_id: str):
    """Get mood history for a session"""
    if not store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    
    moods = store.get_mood_history(session_id)
    return {"session_id": session_id, "mood_history": moods}

@app.get("/session/{session_id}/goals")
async def get_goals(session_id: str):
    """Get goals for a session"""
    if not store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    
    goals = store.get_goals(session_id)
    return {"session_id": session_id, "goals": goals}

@app.get("/session/{session_id}/wins")
async def get_wins(session_id: str):
    """Get wins/achievements for a session"""
    if not store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    
    wins = store.get_wins(session_id)
    return {"session_id": session_id, "wins": wins}

@app.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """Delete a session and all its data"""
    if not store.session_exists(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    
    store.clear_session(session_id)
    return {"message": f"Session {session_id} deleted successfully"}

@app.get("/sessions")
async def list_sessions():
    """List all active sessions"""
    sessions = store.get_all_sessions()
    return {"total_sessions": len(sessions), "session_ids": sessions}

# ============ RUN SERVER ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=APP_DEBUG
    )
