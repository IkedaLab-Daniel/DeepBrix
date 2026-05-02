"""
Stockfish chess engine service for game analysis and blunder detection.
"""
import os
from typing import List, Dict, Any, Optional
import chess
import chess.engine
import chess.pgn
from io import StringIO


class StockfishService:
    """Service for analyzing chess games with Stockfish."""
    
    def __init__(self):
        """Initialize Stockfish service."""
        self.stockfish_path = os.getenv("STOCKFISH_PATH", "/usr/games/stockfish")
        self.depth = int(os.getenv("STOCKFISH_DEPTH", "15"))
        self.engine = None
        
    def _get_engine(self) -> chess.engine.SimpleEngine:
        """Get or create Stockfish engine instance."""
        if self.engine is None:
            self.engine = chess.engine.SimpleEngine.popen_uci(self.stockfish_path)
        return self.engine
    
    def close(self):
        """Close the Stockfish engine."""
        if self.engine:
            self.engine.quit()
            self.engine = None
    
    def parse_pgn(self, pgn_content: str) -> Optional[chess.pgn.Game]:
        """
        Parse PGN content into a chess game.
        
        Args:
            pgn_content: PGN string content
            
        Returns:
            chess.pgn.Game object or None if parsing fails
        """
        try:
            pgn_io = StringIO(pgn_content)
            game = chess.pgn.read_game(pgn_io)
            return game
        except Exception as e:
            print(f"Error parsing PGN: {e}")
            return None
    
    def analyze_position(
        self,
        board: chess.Board,
        depth: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Analyze a single position with Stockfish.
        
        Args:
            board: Chess board position
            depth: Analysis depth (uses default if not specified)
            
        Returns:
            Dictionary with analysis results
        """
        engine = self._get_engine()
        analysis_depth = depth or self.depth
        
        try:
            info = engine.analyse(board, chess.engine.Limit(depth=analysis_depth))
            
            score = info.get("score")
            best_move = info.get("pv")[0] if info.get("pv") else None
            
            # Convert score to centipawns
            if score:
                if score.is_mate():
                    # Mate score: use large value
                    mate_in = score.relative.mate()
                    cp_score = 10000 if mate_in > 0 else -10000
                else:
                    cp_score = score.relative.score()
            else:
                cp_score = 0
            
            return {
                "score": cp_score,
                "best_move": best_move.uci() if best_move else None,
                "mate": score.is_mate() if score else False
            }
        except Exception as e:
            print(f"Error analyzing position: {e}")
            return {
                "score": 0,
                "best_move": None,
                "mate": False
            }
    
    def analyze_game(self, pgn_content: str) -> Dict[str, Any]:
        """
        Analyze a complete chess game and detect blunders/mistakes.
        
        Args:
            pgn_content: PGN string content
            
        Returns:
            Dictionary with game analysis and blunders
        """
        game = self.parse_pgn(pgn_content)
        if not game:
            return {
                "error": "Failed to parse PGN",
                "blunders": [],
                "mistakes": []
            }
        
        board = game.board()
        blunders = []
        mistakes = []
        move_number = 1
        
        # Analyze each move
        for move in game.mainline_moves():
            # Get position before move
            fen_before = board.fen()
            
            # Analyze position before move
            analysis_before = self.analyze_position(board)
            best_move = analysis_before["best_move"]
            best_score = analysis_before["score"]
            
            # Make the move
            played_move = move
            board.push(move)
            
            # Analyze position after move
            analysis_after = self.analyze_position(board)
            actual_score = -analysis_after["score"]  # Negate because it's opponent's turn
            
            # Calculate centipawn loss
            cp_loss = best_score - actual_score
            
            # Classify move
            move_data = {
                "move_number": move_number,
                "move_san": board.san(played_move),
                "move_uci": played_move.uci(),
                "fen": fen_before,
                "cp_loss": cp_loss,
                "best_move": best_move,
                "best_score": best_score,
                "actual_score": actual_score
            }
            
            # Flag blunders (cp_loss > 100) and mistakes (cp_loss > 50)
            if cp_loss > 100:
                blunders.append(move_data)
            elif cp_loss > 50:
                mistakes.append(move_data)
            
            # Increment move number (every 2 plies = 1 full move)
            if board.turn == chess.WHITE:
                move_number += 1
        
        return {
            "blunders": blunders,
            "mistakes": mistakes,
            "total_moves": move_number - 1,
            "game_result": game.headers.get("Result", "*")
        }
    
    def get_best_move(self, fen: str, depth: Optional[int] = None) -> Optional[str]:
        """
        Get the best move for a given position.
        
        Args:
            fen: FEN string of the position
            depth: Analysis depth
            
        Returns:
            Best move in UCI format or None
        """
        try:
            board = chess.Board(fen)
            analysis = self.analyze_position(board, depth)
            return analysis.get("best_move")
        except Exception as e:
            print(f"Error getting best move: {e}")
            return None


# Global instance (lazy initialization)
_stockfish_service: Optional[StockfishService] = None


def get_stockfish_service() -> StockfishService:
    """Get the global Stockfish service instance (lazy initialization)."""
    global _stockfish_service
    if _stockfish_service is None:
        _stockfish_service = StockfishService()
    return _stockfish_service

# Made with Bob
