from typing import Dict, Any
import logging
from langchain_openai import AzureChatOpenAI
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)


class AgentService:
    """Service class for agent-related operations"""

    def __init__(self):
        self.agents = {}
        # load_dotenv()
        # Initialize Azure OpenAI client
        self.llm = AzureChatOpenAI(
            azure_deployment="gpt-4.1-mini",  # Update this to match your deployment name
            api_version="2025-01-01-preview",
        )

        logger.info("AgentService initialized with Azure OpenAI")

    def conversation(self) -> str:
        try:
            user_input = "Hi"
            # Create a simple prompt
            prompt = ChatPromptTemplate.from_messages(
                [
                    ("system", "You are a helpful assistant."),
                    ("user", "{user_input}"),
                ]
            )

            # Call the LLM
            response = self.llm.invoke(prompt.format(user_input=user_input))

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


# Dependency function
def get_agent_service() -> AgentService:
    """Dependency injection for AgentService"""
    return AgentService()
