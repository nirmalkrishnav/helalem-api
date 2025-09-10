from pydantic import BaseModel
from typing import List, Optional, Any, Dict


class AgentRequest(BaseModel):
    """Request model for agent interactions"""
    user_input: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_input": "Hello, can you help me with my question?"
            }
        }


class AgentGraphResponse(BaseModel):
    """Response model for agent graph processing"""
    final_response: str
    orchestrator_output: str
    current_step: str
    messages: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "final_response": "Here's my response to your question...",
                "orchestrator_output": "Analysis: This is a simple question requiring a direct response.",
                "current_step": "response_completed",
                "messages": [
                    "Hello, can you help me with my question?",
                    "Orchestrator Analysis: This is a simple question requiring a direct response.",
                    "Here's my response to your question..."
                ]
            }
        }


class SimpleAgentResponse(BaseModel):
    """Response model for simple agent conversation"""
    response: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "response": "Hello! I'm here to help you with your questions."
            }
        }
