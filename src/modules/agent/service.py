from typing import Dict, Any, Annotated
import logging
from fastapi.params import Depends
from langchain_openai import AzureChatOpenAI
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate

from src.modules.agent.agent import Agent, get_agent


# Configure logging
logger = logging.getLogger(__name__)


async def conversationAsync(user_input: str, agent: Agent) -> str:
    try:
        # Create a simple prompt
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", "You are a helpful assistant. Converse with the human."),
                ("user", "{user_input}"),
            ]
        )

        # Call the LLM using the injected agent (use ainvoke for async)
        response = await agent.llm.ainvoke(prompt.format(user_input=user_input))

        # Get the content as string
        content = (
            response.content
            if isinstance(response.content, str)
            else str(response.content)
        )

        # Print the response
        print(f"LLM Response: {content}")

        return content

    except Exception as e:
        logger.error(f"Error calling LLM for agent: {str(e)}")
        return f"Error: {str(e)}"


async def process_with_agent_graph(user_input: str, agent: Agent) -> Dict[str, Any]:
    """
    Process user input through the agent graph workflow
    """
    try:
        logger.info(f"Processing user input through agent graph: {user_input}")
        
        # Use the agent graph to process the input
        result = await agent.agent_graph.process(user_input)
        
        logger.info("Agent graph processing completed")
        return result
        
    except Exception as e:
        logger.error(f"Error processing with agent graph: {str(e)}")
        return {
            "final_response": f"Error: {str(e)}",
            "orchestrator_output": "",
            "current_step": "error",
            "messages": []
        }


async def process_role_playing_with_agent_graph(user_input: str, role: str, language: str, agent: Agent) -> Dict[str, Any]:
    """
    Process role-playing input through the agent graph workflow
    """
    try:
        logger.info(f"Processing role-playing input - Role: {role}, Language: {language}, Input: {user_input}")
        
        # Use the agent graph to process the role-playing input
        result = await agent.agent_graph.process_role_playing(user_input, role, language)
        
        logger.info("Role-playing agent graph processing completed")
        return result
        
    except Exception as e:
        logger.error(f"Error processing role-playing with agent graph: {str(e)}")
        return {
            "final_response": f"Error: {str(e)}",
            "orchestrator_output": "",
            "current_step": "error",
            "messages": [],
            "role": role,
            "language": language
        }
