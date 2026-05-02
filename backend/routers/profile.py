"""
Profile router - handles bias profile retrieval.
"""
from typing import Optional
from uuid import UUID
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db
from db.models import Session as GameSession, BiasProfile, Blunder

router = APIRouter()


# Pydantic models
class BiasProfileData(BaseModel):
    """Bias profile data."""
    sunk_cost_fallacy: int
    tunnel_vision: int
    overconfidence_bias: int
    confirmation_bias: int
    availability_heuristic: int
    loss_aversion: int
    anchoring_bias: int
    salience_bias: int


class ProfileResponse(BaseModel):
    """Response model for profile retrieval."""
    session_id: str
    player_name: Optional[str]
    created_at: datetime
    bias_profile: BiasProfileData
    total_blunders: int
    total_mistakes: int
    total_moves: int


@router.get("/profile/{session_id}", response_model=ProfileResponse)
async def get_profile(
    session_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieve bias profile for a specific game session.
    
    Args:
        session_id: UUID of the game session
        
    Returns:
        Profile with bias scores and game statistics
    """
    try:
        # Get session
        session_query = select(GameSession).where(GameSession.id == session_id)
        session_result = await db.execute(session_query)
        game_session = session_result.scalar_one_or_none()
        
        if not game_session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get bias profile
        profile_query = select(BiasProfile).where(BiasProfile.session_id == session_id)
        profile_result = await db.execute(profile_query)
        bias_profile = profile_result.scalar_one_or_none()
        
        if not bias_profile:
            raise HTTPException(status_code=404, detail="Bias profile not found for this session")
        
        # Get blunders count
        blunders_query = select(Blunder).where(
            Blunder.session_id == session_id,
            Blunder.cp_loss > 100
        )
        blunders_result = await db.execute(blunders_query)
        blunders = blunders_result.scalars().all()
        
        # Get mistakes count
        mistakes_query = select(Blunder).where(
            Blunder.session_id == session_id,
            Blunder.cp_loss > 50,
            Blunder.cp_loss <= 100
        )
        mistakes_result = await db.execute(mistakes_query)
        mistakes = mistakes_result.scalars().all()
        
        # Calculate total moves (approximate from highest move number)
        all_moves_query = select(Blunder).where(Blunder.session_id == session_id)
        all_moves_result = await db.execute(all_moves_query)
        all_moves = all_moves_result.scalars().all()
        total_moves = max([m.move_number for m in all_moves], default=0)
        
        return ProfileResponse(
            session_id=str(game_session.id),
            player_name=game_session.player_name,
            created_at=game_session.created_at,
            bias_profile=BiasProfileData(
                sunk_cost_fallacy=bias_profile.sunk_cost_fallacy,
                tunnel_vision=bias_profile.tunnel_vision,
                overconfidence_bias=bias_profile.overconfidence_bias,
                confirmation_bias=bias_profile.confirmation_bias,
                availability_heuristic=bias_profile.availability_heuristic,
                loss_aversion=bias_profile.loss_aversion,
                anchoring_bias=bias_profile.anchoring_bias,
                salience_bias=bias_profile.salience_bias
            ),
            total_blunders=len(blunders),
            total_mistakes=len(mistakes),
            total_moves=total_moves
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in get_profile: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/sessions")
async def list_sessions(
    limit: int = 10,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """
    List recent game sessions.
    
    Args:
        limit: Maximum number of sessions to return
        offset: Number of sessions to skip
        
    Returns:
        List of sessions with basic info
    """
    try:
        query = select(GameSession).order_by(GameSession.created_at.desc()).limit(limit).offset(offset)
        result = await db.execute(query)
        sessions = result.scalars().all()
        
        return {
            "sessions": [
                {
                    "session_id": str(s.id),
                    "player_name": s.player_name,
                    "created_at": s.created_at.isoformat()
                }
                for s in sessions
            ],
            "count": len(sessions)
        }
        
    except Exception as e:
        print(f"Error in list_sessions: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# Made with Bob
