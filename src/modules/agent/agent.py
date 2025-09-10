from typing import List, TypedDict, Union
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import AzureChatOpenAI

# Load environment variables
load_dotenv()

class AgentState(TypedDict):
    messages: List[Union[HumanMessage, AIMessage]]


class Agent:
    def __init__(self):
        self.agents = {}
        # load_dotenv()
        # Initialize Azure OpenAI client
        self.llm = AzureChatOpenAI(
            azure_deployment="gpt-4.1-mini",  # Update this to match your deployment name
            api_version="2025-01-01-preview",
        )


def get_agent() -> Agent:
    """Dependency injection factory for Agent instance"""
    return Agent()
