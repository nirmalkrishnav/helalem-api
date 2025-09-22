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


class RolePlayingAgentRequest(BaseModel):
    """Request model for role-playing agent interactions"""
    user_input: str
    role: str  # The role the agent should play (e.g., "teacher", "doctor", "friend")
    language: str  # The target language for responses (e.g., "hindi", "spanish", "arabic")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_input": "Hello, how are you?",
                "role": "teacher",
                "language": "hindi"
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


class RolePlayingAgentResponse(BaseModel):
    """Response model for role-playing agent interactions"""
    final_response: str
    orchestrator_output: str
    current_step: str
    messages: List[str]
    role: str
    language: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "final_response": "{\"message\": \"Namaste! Main aapka teacher hun. Kaise madad kar sakta hun?\", \"translation\": \"Hello! I am your teacher. How can I help you?\"}",
                "orchestrator_output": "Analysis: User greeting in role-playing context as teacher in Hindi.",
                "current_step": "response_completed",
                "messages": [
                    "Hello, how are you?",
                    "Orchestrator Analysis: User greeting in role-playing context as teacher in Hindi.",
                    "{\"message\": \"Namaste! Main aapka teacher hun. Kaise madad kar sakta hun?\", \"translation\": \"Hello! I am your teacher. How can I help you?\"}"
                ],
                "role": "teacher",
                "language": "hindi"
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
