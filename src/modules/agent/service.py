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
