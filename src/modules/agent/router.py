from typing_extensions import Annotated
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any
import logging
from src.modules.agent.agent import Agent, get_agent
from src.modules.agent.service import conversationAsync

# Configure logging
logger = logging.getLogger(__name__)

# Create router instance
router = APIRouter(
    prefix="/agent",
    tags=["agent"],
    responses={404: {"description": "Not found"}},
)


@router.post("/conversation")
async def conversation(user_input: str, agent: Annotated[Agent, Depends(get_agent)]):
    """
    Perform an action with the specified agent
    """
    try:
        return await conversationAsync(user_input, agent)
    except Exception as e:
        logger.error(f"Error performing action for agent: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
