"""
Chat router - handles RAG-powered chat interactions.
"""
from typing import List, Optional, Dict, Any
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db
from db.models import Session as GameSession, ChatMessage
from services.groq_service import get_groq_service
from services.watsonx_service import get_watsonx_service
from services.embedding_service import get_embedding_service
from db.vector_store import similarity_search

router = APIRouter()


# Pydantic models
class ChatMessageModel(BaseModel):
    """Chat message model."""
    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content")


class SourceCitation(BaseModel):
    """Source citation model."""
    document: str
    chunk: int
    relevance: float


class ChatRequest(BaseModel):
    """Request model for chat."""
    session_id: str = Field(..., description="Game session ID")
    message: str = Field(..., description="User message")
    history: Optional[List[ChatMessageModel]] = Field(default=[], description="Conversation history")


class ChatResponse(BaseModel):
    """Response model for chat."""
    response: str
    sources: List[Dict[str, Any]]


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    RAG-powered chat endpoint.
    
    Pipeline:
    1. Embed user message with sentence-transformers
    2. Retrieve relevant context from pgvector (knowledge base + game data)
    3. Generate grounded response with IBM watsonx.ai Granite
    4. Refine response with Groq Llama for conversational quality
    5. Return response with source citations
    """
    try:
        # Validate session exists
        session_id = UUID(request.session_id)
        session_query = select(GameSession).where(GameSession.id == session_id)
        session_result = await db.execute(session_query)
        game_session = session_result.scalar_one_or_none()
        
        if not game_session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get services
        embedding_service = get_embedding_service()
        watsonx_service = get_watsonx_service()
        groq_service = get_groq_service()
        
        # Step 1: Embed user message
        message_embedding = embedding_service.embed_text(request.message)
        
        # Step 2: Retrieve relevant context from knowledge base
        retrieved_contexts = await similarity_search(
            db,
            message_embedding,
            top_k=5
        )
        
        # Step 3: Generate grounded response with watsonx.ai
        conversation_history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.history
        ]
        
        grounded_result = watsonx_service.generate_grounded_response(
            request.message,
            retrieved_contexts,
            conversation_history
        )
        
        # Step 4: Refine with Groq for conversational quality
        refined_response = groq_service.refine_chat_response(
            request.message,
            grounded_result["response"],
            conversation_history
        )
        
        # Step 5: Save messages to database
        user_message = ChatMessage(
            session_id=session_id,
            role="user",
            content=request.message
        )
        db.add(user_message)
        
        assistant_message = ChatMessage(
            session_id=session_id,
            role="assistant",
            content=refined_response,
            sources=grounded_result["sources"]
        )
        db.add(assistant_message)
        
        await db.commit()
        
        return ChatResponse(
            response=refined_response,
            sources=grounded_result["sources"]
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid session ID: {str(e)}")
    except Exception as e:
        print(f"Error in chat: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/chat/history/{session_id}")
async def get_chat_history(
    session_id: UUID,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieve chat history for a session.
    
    Args:
        session_id: Game session ID
        limit: Maximum number of messages to return
        
    Returns:
        List of chat messages
    """
    try:
        # Validate session exists
        session_query = select(GameSession).where(GameSession.id == session_id)
        session_result = await db.execute(session_query)
        game_session = session_result.scalar_one_or_none()
        
        if not game_session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get chat messages
        messages_query = select(ChatMessage).where(
            ChatMessage.session_id == session_id
        ).order_by(ChatMessage.created_at.asc()).limit(limit)
        
        messages_result = await db.execute(messages_query)
        messages = messages_result.scalars().all()
        
        return {
            "session_id": str(session_id),
            "messages": [
                {
                    "role": msg.role,
                    "content": msg.content,
                    "sources": msg.sources,
                    "created_at": msg.created_at.isoformat()
                }
                for msg in messages
            ],
            "count": len(messages)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in get_chat_history: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# Made with Bob
