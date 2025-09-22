from typing_extensions import Annotated
from fastapi import APIRouter, Depends, HTTPException, Body
from typing import Dict, Any
import logging
from src.modules.agent.agent import Agent, get_agent
from src.modules.agent.service import conversationAsync, process_with_agent_graph
from src.modules.agent.models import AgentRequest, AgentGraphResponse, SimpleAgentResponse, RolePlayingAgentRequest, RolePlayingAgentResponse

# Configure logging
logger = logging.getLogger(__name__)

# Create router instance
router = APIRouter(
    prefix="/agent",
    tags=["agent"],
    responses={404: {"description": "Not found"}},
)


@router.post("/conversation", response_model=SimpleAgentResponse)
async def conversation(
    request: AgentRequest,
    agent: Annotated[Agent, Depends(get_agent)]
) -> SimpleAgentResponse:
    """
    Perform a simple conversation with the agent
    """
    try:
        response = await conversationAsync(request.user_input, agent)
        return SimpleAgentResponse(response=response)
    except Exception as e:
        logger.error(f"Error performing action for agent: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/graph", response_model=AgentGraphResponse)
async def agent_graph_process(
    request: AgentRequest,
    agent: Annotated[Agent, Depends(get_agent)]
) -> AgentGraphResponse:
    """
    Process user input through the agent graph workflow:
    start -> orchestrator_agent -> response_agent -> end
    
    The orchestrator agent analyzes the input and provides processing instructions,
    then the response agent generates the final response based on that analysis.
    """
    try:
        logger.info(f"Processing through agent graph: {request.user_input}")
        result = await process_with_agent_graph(request.user_input, agent)
        return AgentGraphResponse(**result)
    except Exception as e:
        logger.error(f"Error in agent graph processing: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/role-playing", response_model=RolePlayingAgentResponse)
async def role_playing_conversation(
    request: RolePlayingAgentRequest,
    agent: Annotated[Agent, Depends(get_agent)]
) -> RolePlayingAgentResponse:
    """
    Engage in role-playing conversation with the agent.
    
    The agent will play the specified role and respond in the target language
    (written in English characters/transliteration).
    
    Example:
    - role: "teacher"
    - language: "hindi" 
    - user_input: "Hello, how are you?"
    - response: "Namaste! Main aapka teacher hun. Main theek hun, dhanyawad!"
    """
    try:
        logger.info(f"Processing role-playing request - Role: {request.role}, Language: {request.language}")
        result = await agent.process_role_playing_message(
            request.user_input, 
            request.role, 
            request.language
        )
        return RolePlayingAgentResponse(**result)
    except Exception as e:
        logger.error(f"Error in role-playing processing: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
