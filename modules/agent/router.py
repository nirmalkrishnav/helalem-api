from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any
import logging
from .service import AgentService, get_agent_service

# Configure logging
logger = logging.getLogger(__name__)

# Create router instance
router = APIRouter(
    prefix="/agent",
    tags=["agent"],
    responses={404: {"description": "Not found"}},
)


@router.post("/conversation")
async def conversation(agent_id:str, agent_service: AgentService = Depends(get_agent_service)):
    """
    Perform an action with the specified agent
    """
    try:

        logger.info(f"conversation action for agent")

        return agent_service.conversation(agent_id)
    except Exception as e:
        logger.error(f"Error performing action for agent: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
