"""
Analysis router - handles PGN upload and game analysis.
"""
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_db
from db.models import Session as GameSession, Blunder, BiasProfile
from services.bias_mapper import get_bias_mapper

router = APIRouter()


# Pydantic models
class BlunderResponse(BaseModel):
    """Response model for a single blunder."""
    move_number: int
    move_san: str
    fen: str
    cp_loss: int
    best_move: str
    bias_type: Optional[str] = None
    bias_score: Optional[int] = None
    citation: Optional[str] = None


class BiasProfileResponse(BaseModel):
    """Response model for bias profile."""
    sunk_cost_fallacy: int
    tunnel_vision: int
    overconfidence_bias: int
    confirmation_bias: int
    availability_heuristic: int
    loss_aversion: int
    anchoring_bias: int
    salience_bias: int


class AnalysisResponse(BaseModel):
    """Response model for game analysis."""
    session_id: str
    blunders: List[BlunderResponse]
    mistakes: List[BlunderResponse]
    bias_profile: BiasProfileResponse
    pattern_analysis: Optional[str] = None
    total_moves: int
    game_result: str


class AnalyzeRequest(BaseModel):
    """Request model for PGN analysis."""
    pgn: str = Field(..., description="PGN content of the chess game")
    player_name: Optional[str] = Field(None, description="Player name (optional)")


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_game(
    request: AnalyzeRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Analyze a chess game from PGN and detect cognitive biases.
    
    Pipeline:
    1. Parse PGN with python-chess
    2. Analyze with Stockfish (depth=15)
    3. Detect blunders (cp_loss > 100) and mistakes (cp_loss > 50)
    4. Analyze patterns with Groq Llama
    5. Retrieve relevant knowledge with RAG
    6. Classify biases with IBM watsonx.ai Granite
    7. Generate bias profile
    """
    try:
        # Get bias mapper service
        bias_mapper = get_bias_mapper()
        
        # Run full analysis pipeline
        analysis_result = await bias_mapper.analyze_game_for_biases(
            request.pgn,
            db
        )
        
        # Check for errors
        if "error" in analysis_result:
            raise HTTPException(status_code=400, detail=analysis_result["error"])
        
        # Create session in database
        game_session = GameSession(
            pgn_content=request.pgn,
            player_name=request.player_name
        )
        db.add(game_session)
        await db.flush()
        
        # Save blunders
        for blunder_data in analysis_result["blunders"]:
            blunder = Blunder(
                session_id=game_session.id,
                move_number=blunder_data["move_number"],
                move_san=blunder_data["move_san"],
                fen=blunder_data["fen"],
                cp_loss=blunder_data["cp_loss"],
                best_move=blunder_data["best_move"],
                bias_type=blunder_data.get("bias_type"),
                bias_score=blunder_data.get("bias_score"),
                citation=blunder_data.get("citation")
            )
            db.add(blunder)
        
        # Save mistakes
        for mistake_data in analysis_result.get("mistakes", []):
            mistake = Blunder(
                session_id=game_session.id,
                move_number=mistake_data["move_number"],
                move_san=mistake_data["move_san"],
                fen=mistake_data["fen"],
                cp_loss=mistake_data["cp_loss"],
                best_move=mistake_data["best_move"]
            )
            db.add(mistake)
        
        # Save bias profile
        bias_profile_data = analysis_result["bias_profile"]
        bias_profile = BiasProfile(
            session_id=game_session.id,
            sunk_cost_fallacy=bias_profile_data["sunk_cost_fallacy"],
            tunnel_vision=bias_profile_data["tunnel_vision"],
            overconfidence_bias=bias_profile_data["overconfidence_bias"],
            confirmation_bias=bias_profile_data["confirmation_bias"],
            availability_heuristic=bias_profile_data["availability_heuristic"],
            loss_aversion=bias_profile_data["loss_aversion"],
            anchoring_bias=bias_profile_data["anchoring_bias"],
            salience_bias=bias_profile_data["salience_bias"]
        )
        db.add(bias_profile)
        
        await db.commit()
        
        # Format response
        return AnalysisResponse(
            session_id=str(game_session.id),
            blunders=[BlunderResponse(**b) for b in analysis_result["blunders"]],
            mistakes=[BlunderResponse(**m) for m in analysis_result.get("mistakes", [])],
            bias_profile=BiasProfileResponse(**bias_profile_data),
            pattern_analysis=analysis_result.get("pattern_analysis"),
            total_moves=analysis_result.get("total_moves", 0),
            game_result=analysis_result.get("game_result", "*")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in analyze_game: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/analyze/upload", response_model=AnalysisResponse)
async def analyze_game_upload(
    file: UploadFile = File(..., description="PGN file"),
    player_name: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Analyze a chess game from uploaded PGN file.
    Alternative endpoint that accepts file upload instead of JSON.
    """
    try:
        # Read file content
        pgn_content = await file.read()
        pgn_text = pgn_content.decode("utf-8")
        
        # Create request and call main analyze endpoint logic
        request = AnalyzeRequest(pgn=pgn_text, player_name=player_name)
        return await analyze_game(request, db)
        
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Invalid PGN file encoding. Please use UTF-8.")
    except Exception as e:
        print(f"Error in analyze_game_upload: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# Made with Bob
