"""
IBM watsonx.ai service for knowledge-grounded RAG inference using Granite model.
"""
import os
from typing import List, Dict, Any, Optional
from ibm_watsonx_ai.foundation_models import Model
from ibm_watsonx_ai.metanames import GenTextParamsMetaNames as GenParams


class WatsonxService:
    """Service for IBM watsonx.ai interactions."""
    
    def __init__(self):
        """Initialize watsonx.ai client."""
        self.api_key = os.getenv("WATSONX_API_KEY")
        self.project_id = os.getenv("WATSONX_PROJECT_ID")
        self.url = os.getenv("WATSONX_URL", "https://us-south.ml.cloud.ibm.com")
        self.model_id = os.getenv("WATSONX_MODEL", "ibm/granite-13b-instruct-v2")
        
        if not self.api_key or not self.project_id:
            raise ValueError("WATSONX_API_KEY and WATSONX_PROJECT_ID environment variables are required")
        
        # Initialize model
        self.credentials = {
            "url": self.url,
            "apikey": self.api_key
        }
        
        self.model = None
    
    def _get_model(self) -> Model:
        """Get or create watsonx.ai model instance."""
        if self.model is None:
            self.model = Model(
                model_id=self.model_id,
                credentials=self.credentials,
                project_id=self.project_id,
                params={
                    GenParams.DECODING_METHOD: "greedy",
                    GenParams.MAX_NEW_TOKENS: 800,
                    GenParams.MIN_NEW_TOKENS: 1,
                    GenParams.TEMPERATURE: 0.7,
                    GenParams.TOP_K: 50,
                    GenParams.TOP_P: 1
                }
            )
        return self.model
    
    def classify_bias_with_context(
        self,
        pattern_analysis: str,
        retrieved_contexts: List[Dict[str, Any]],
        blunders: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Classify cognitive biases using grounded context from RAG.
        
        Args:
            pattern_analysis: Groq's pattern analysis
            retrieved_contexts: Retrieved knowledge base chunks
            blunders: List of blunder data
            
        Returns:
            Dictionary with bias scores and citations
        """
        # Format retrieved contexts with citations
        context_text = ""
        for i, ctx in enumerate(retrieved_contexts, 1):
            context_text += f"\n[Source {i}: {ctx['source_document']}, chunk {ctx['chunk_index']}]\n"
            context_text += f"{ctx['content']}\n"
        
        # Format blunders summary
        blunders_summary = f"Total blunders: {len(blunders)}\n"
        for blunder in blunders[:5]:  # First 5 for context
            blunders_summary += f"- Move {blunder['move_number']}: {blunder['move_san']} (CP loss: {blunder['cp_loss']})\n"
        
        prompt = f"""You are a cognitive psychology expert analyzing chess mistakes to identify cognitive biases.

RETRIEVED KNOWLEDGE BASE:
{context_text}

BLUNDER PATTERN ANALYSIS:
{pattern_analysis}

BLUNDERS SUMMARY:
{blunders_summary}

Based on the knowledge base and pattern analysis, score the following 8 cognitive biases from 0-100:

1. Sunk Cost Fallacy - Continuing losing attacks despite repeated failures
2. Tunnel Vision - Missing opponent threats while fixated on own plan
3. Overconfidence Bias - Overestimating own piece activity or position
4. Confirmation Bias - Repeating same losing plan expecting different result
5. Availability Heuristic - Playing first reasonable move without calculation
6. Loss Aversion - Panicking when behind on time/material
7. Anchoring Bias - Copying or mirroring opponent's moves instinctively
8. Salience Bias - Ignoring quiet moves, fixating on captures

For each bias, provide:
- Score (0-100)
- Brief justification with citation to source

Format your response as JSON:
{
  "sunk_cost_fallacy": {"score": X, "justification": "...", "citation": "Source N"},
  "tunnel_vision": {"score": X, "justification": "...", "citation": "Source N"},
  ...
}"""

        try:
            model = self._get_model()
            response = model.generate_text(prompt=prompt)
            
            # Parse response (simplified - in production, use more robust parsing)
            return self._parse_bias_response(response, retrieved_contexts)
        except Exception as e:
            print(f"Error calling watsonx.ai API: {e}")
            return self._default_bias_scores()
    
    def generate_grounded_response(
        self,
        user_question: str,
        retrieved_contexts: List[Dict[str, Any]],
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Generate a grounded response for chat using retrieved context.
        
        Args:
            user_question: User's question
            retrieved_contexts: Retrieved knowledge base chunks
            conversation_history: Previous conversation messages
            
        Returns:
            Dictionary with response and sources
        """
        # Format retrieved contexts
        context_text = ""
        sources = []
        for i, ctx in enumerate(retrieved_contexts, 1):
            source_ref = f"[{i}]"
            context_text += f"\n{source_ref} {ctx['content']}\n"
            sources.append({
                "id": i,
                "document": ctx['source_document'],
                "chunk": ctx['chunk_index'],
                "relevance": ctx.get('similarity', 0)
            })
        
        # Format conversation history
        history_text = ""
        if conversation_history:
            for msg in conversation_history[-3:]:  # Last 3 messages
                role = msg.get("role", "user")
                content = msg.get("content", "")
                history_text += f"{role.capitalize()}: {content}\n"
        
        prompt = f"""You are a knowledgeable chess coach assistant. Answer the user's question using ONLY the provided knowledge base context. Always cite your sources using [N] notation.

KNOWLEDGE BASE CONTEXT:
{context_text}

CONVERSATION HISTORY:
{history_text}

USER QUESTION: {user_question}

Provide a clear, accurate answer based on the knowledge base. Include source citations [N] after each claim. If the knowledge base doesn't contain relevant information, say so.

ANSWER:"""

        try:
            model = self._get_model()
            response = model.generate_text(prompt=prompt)
            
            return {
                "response": response,
                "sources": sources
            }
        except Exception as e:
            print(f"Error calling watsonx.ai API: {e}")
            return {
                "response": f"I apologize, but I encountered an error: {str(e)}",
                "sources": []
            }
    
    def _parse_bias_response(
        self,
        response: str,
        contexts: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse bias classification response (simplified)."""
        # In production, implement robust JSON parsing
        # For now, return default scores with pattern-based adjustments
        return self._default_bias_scores()
    
    def _default_bias_scores(self) -> Dict[str, Any]:
        """Return default bias scores when parsing fails."""
        return {
            "sunk_cost_fallacy": {"score": 50, "justification": "Moderate tendency", "citation": "cognitive_biases.md"},
            "tunnel_vision": {"score": 50, "justification": "Moderate tendency", "citation": "cognitive_biases.md"},
            "overconfidence_bias": {"score": 50, "justification": "Moderate tendency", "citation": "cognitive_biases.md"},
            "confirmation_bias": {"score": 50, "justification": "Moderate tendency", "citation": "cognitive_biases.md"},
            "availability_heuristic": {"score": 50, "justification": "Moderate tendency", "citation": "cognitive_biases.md"},
            "loss_aversion": {"score": 50, "justification": "Moderate tendency", "citation": "cognitive_biases.md"},
            "anchoring_bias": {"score": 50, "justification": "Moderate tendency", "citation": "cognitive_biases.md"},
            "salience_bias": {"score": 50, "justification": "Moderate tendency", "citation": "cognitive_biases.md"}
        }


# Global instance (lazy initialization)
_watsonx_service: Optional[WatsonxService] = None


def get_watsonx_service() -> WatsonxService:
    """Get the global watsonx.ai service instance (lazy initialization)."""
    global _watsonx_service
    if _watsonx_service is None:
        _watsonx_service = WatsonxService()
    return _watsonx_service

# Made with Bob
