"""
Groq API service for LLM reasoning using Llama 3.1 70B.
Used for: 1) Blunder pattern analysis, 2) Final chat reasoning
"""
import os
from typing import List, Dict, Any, Optional
from groq import Groq


class GroqService:
    """Service for Groq API interactions."""
    
    def __init__(self):
        """Initialize Groq client."""
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")
        
        if not self.api_key:
            raise ValueError("GROQ_API_KEY environment variable is required")
        
        self.client = Groq(api_key=self.api_key)
    
    def analyze_blunder_patterns(self, blunders: List[Dict[str, Any]]) -> str:
        """
        Analyze blunder patterns to identify behavioral tendencies.
        
        Args:
            blunders: List of blunder data dictionaries
            
        Returns:
            Pattern analysis text
        """
        # Format blunders for the prompt
        blunder_descriptions = []
        for i, blunder in enumerate(blunders, 1):
            desc = (
                f"{i}. Move {blunder['move_number']}: {blunder['move_san']} "
                f"(CP loss: {blunder['cp_loss']}, Best: {blunder['best_move']})"
            )
            blunder_descriptions.append(desc)
        
        blunders_text = "\n".join(blunder_descriptions)
        
        prompt = f"""You are a chess psychology expert analyzing a player's mistakes.

Here are the blunders from a chess game:

{blunders_text}

Analyze the PATTERN across all these mistakes. What behavioral tendencies do they reveal?

Consider these aspects:
- Are they repeating the same type of mistake?
- Do they miss defensive moves or offensive opportunities?
- Are they fixated on certain piece types or move patterns?
- Do they show signs of time pressure or emotional decision-making?
- Are they overcommitting to losing plans?

Group the mistakes by pattern type and describe each pattern clearly. Focus on the psychological and cognitive aspects, not just the chess moves."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert chess psychologist who identifies cognitive patterns in chess mistakes."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error calling Groq API for pattern analysis: {e}")
            return f"Error analyzing patterns: {str(e)}"
    
    def refine_chat_response(
        self,
        user_message: str,
        grounded_context: str,
        conversation_history: List[Dict[str, str]]
    ) -> str:
        """
        Refine watsonx.ai grounded response with conversational reasoning.
        
        Args:
            user_message: User's question
            grounded_context: Context from watsonx.ai with citations
            conversation_history: Previous messages
            
        Returns:
            Refined response text
        """
        # Build conversation context
        history_text = ""
        for msg in conversation_history[-5:]:  # Last 5 messages for context
            role = msg.get("role", "user")
            content = msg.get("content", "")
            history_text += f"{role.capitalize()}: {content}\n"
        
        prompt = f"""You are a helpful chess coach assistant. Based on the grounded information provided, give a clear and conversational response to the user's question.

Conversation History:
{history_text}

User's Question: {user_message}

Grounded Information (with citations):
{grounded_context}

Provide a natural, conversational response that:
1. Directly answers the user's question
2. Uses the grounded information and maintains citations
3. Relates to their specific chess game if relevant
4. Offers actionable advice when appropriate
5. Is encouraging and educational

Response:"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a knowledgeable and encouraging chess coach who helps players understand their cognitive biases and improve their game."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.8,
                max_tokens=800
            )
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error calling Groq API for chat refinement: {e}")
            return grounded_context  # Fallback to grounded context
    
    def generate_completion(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """
        General purpose completion generation.
        
        Args:
            prompt: User prompt
            system_message: Optional system message
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        messages = []
        
        if system_message:
            messages.append({
                "role": "system",
                "content": system_message
            })
        
        messages.append({
            "role": "user",
            "content": prompt
        })
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error calling Groq API: {e}")
            return f"Error generating response: {str(e)}"


# Global instance (lazy initialization)
_groq_service: Optional[GroqService] = None


def get_groq_service() -> GroqService:
    """Get the global Groq service instance (lazy initialization)."""
    global _groq_service
    if _groq_service is None:
        _groq_service = GroqService()
    return _groq_service

# Made with Bob
