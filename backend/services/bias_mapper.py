"""
Bias mapper service - orchestrates the full cognitive bias detection pipeline.
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from services.stockfish_service import get_stockfish_service
from services.groq_service import get_groq_service
from services.watsonx_service import get_watsonx_service
from services.embedding_service import get_embedding_service
from db.vector_store import similarity_search


class BiasMapper:
    """Orchestrates the full bias detection pipeline."""
    
    def __init__(self):
        """Initialize bias mapper with all required services."""
        self.stockfish = get_stockfish_service()
        self.groq = get_groq_service()
        self.watsonx = get_watsonx_service()
        self.embeddings = get_embedding_service()
    
    async def analyze_game_for_biases(
        self,
        pgn_content: str,
        db_session: AsyncSession
    ) -> Dict[str, Any]:
        """
        Complete pipeline: PGN → Stockfish → Groq → RAG → watsonx.ai → Bias Profile
        
        Args:
            pgn_content: PGN string content
            db_session: Database session for RAG retrieval
            
        Returns:
            Dictionary with blunders, bias profile, and analysis
        """
        # Step 1: Analyze game with Stockfish
        print("Step 1: Analyzing game with Stockfish...")
        game_analysis = self.stockfish.analyze_game(pgn_content)
        
        if "error" in game_analysis:
            return {
                "error": game_analysis["error"],
                "blunders": [],
                "bias_profile": self._empty_bias_profile()
            }
        
        blunders = game_analysis["blunders"]
        mistakes = game_analysis["mistakes"]
        
        if not blunders and not mistakes:
            return {
                "message": "No significant mistakes found in this game!",
                "blunders": [],
                "mistakes": [],
                "bias_profile": self._empty_bias_profile()
            }
        
        # Step 2: Analyze patterns with Groq
        print("Step 2: Analyzing blunder patterns with Groq...")
        all_errors = blunders + mistakes
        pattern_analysis = self.groq.analyze_blunder_patterns(all_errors)
        
        # Step 3: Retrieve relevant knowledge base context
        print("Step 3: Retrieving relevant context from knowledge base...")
        # Embed the pattern analysis for similarity search
        pattern_embedding = self.embeddings.embed_text(pattern_analysis)
        retrieved_contexts = await similarity_search(
            db_session,
            pattern_embedding,
            top_k=8  # Get top 8 relevant chunks
        )
        
        # Step 4: Classify biases with watsonx.ai using grounded context
        print("Step 4: Classifying biases with watsonx.ai...")
        bias_classification = self.watsonx.classify_bias_with_context(
            pattern_analysis,
            retrieved_contexts,
            blunders
        )
        
        # Step 5: Map biases to blunders and create profile
        print("Step 5: Creating bias profile...")
        bias_profile = self._create_bias_profile(bias_classification)
        annotated_blunders = self._annotate_blunders_with_biases(
            blunders,
            bias_classification,
            retrieved_contexts
        )
        
        return {
            "blunders": annotated_blunders,
            "mistakes": mistakes,
            "bias_profile": bias_profile,
            "pattern_analysis": pattern_analysis,
            "total_moves": game_analysis["total_moves"],
            "game_result": game_analysis["game_result"]
        }
    
    def _create_bias_profile(self, bias_classification: Dict[str, Any]) -> Dict[str, int]:
        """
        Create bias profile with scores 0-100 for each bias.
        
        Args:
            bias_classification: Classification results from watsonx.ai
            
        Returns:
            Dictionary with bias scores
        """
        profile = {}
        
        bias_keys = [
            "sunk_cost_fallacy",
            "tunnel_vision",
            "overconfidence_bias",
            "confirmation_bias",
            "availability_heuristic",
            "loss_aversion",
            "anchoring_bias",
            "salience_bias"
        ]
        
        for key in bias_keys:
            if key in bias_classification:
                profile[key] = bias_classification[key].get("score", 50)
            else:
                profile[key] = 50  # Default moderate score
        
        return profile
    
    def _annotate_blunders_with_biases(
        self,
        blunders: List[Dict[str, Any]],
        bias_classification: Dict[str, Any],
        contexts: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Annotate each blunder with its primary bias type and citation.
        
        Args:
            blunders: List of blunder data
            bias_classification: Bias classification results
            contexts: Retrieved knowledge base contexts
            
        Returns:
            Annotated blunders list
        """
        # Find the dominant bias
        dominant_bias = max(
            bias_classification.items(),
            key=lambda x: x[1].get("score", 0) if isinstance(x[1], dict) else 0
        )
        
        bias_name = dominant_bias[0].replace("_", " ").title()
        citation = dominant_bias[1].get("citation", "cognitive_biases.md") if isinstance(dominant_bias[1], dict) else "cognitive_biases.md"
        
        # Annotate blunders
        annotated = []
        for blunder in blunders:
            annotated_blunder = blunder.copy()
            annotated_blunder["bias_type"] = bias_name
            annotated_blunder["bias_score"] = dominant_bias[1].get("score", 50) if isinstance(dominant_bias[1], dict) else 50
            annotated_blunder["citation"] = citation
            annotated.append(annotated_blunder)
        
        return annotated
    
    def _empty_bias_profile(self) -> Dict[str, int]:
        """Return an empty bias profile with all scores at 0."""
        return {
            "sunk_cost_fallacy": 0,
            "tunnel_vision": 0,
            "overconfidence_bias": 0,
            "confirmation_bias": 0,
            "availability_heuristic": 0,
            "loss_aversion": 0,
            "anchoring_bias": 0,
            "salience_bias": 0
        }


# Global instance (lazy initialization)
_bias_mapper: Optional[BiasMapper] = None


def get_bias_mapper() -> BiasMapper:
    """Get the global bias mapper instance (lazy initialization)."""
    global _bias_mapper
    if _bias_mapper is None:
        _bias_mapper = BiasMapper()
    return _bias_mapper

# Made with Bob
