from typing import List, TypedDict, Union, Dict, Any
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
import logging

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

class AgentState(TypedDict):
    messages: List[BaseMessage]
    user_input: str
    orchestrator_output: str
    final_response: str
    current_step: str


class AgentGraph:
    def __init__(self):
        self.llm = AzureChatOpenAI(
            azure_deployment="gpt-4.1-mini",  # Update this to match your deployment name
            api_version="2025-01-01-preview",
        )
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """Build the agent graph with the specified flow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("orchestrator_agent", self.orchestrator_agent)
        workflow.add_node("response_agent", self.response_agent)
        
        # Define the graph flow: start -> orchestrator_agent -> response_agent -> end
        workflow.set_entry_point("orchestrator_agent")
        workflow.add_edge("orchestrator_agent", "response_agent")
        workflow.add_edge("response_agent", END)
        
        return workflow.compile()
    
    async def orchestrator_agent(self, state: AgentState) -> AgentState:
        """
        Orchestrator agent that analyzes the user input and determines the processing strategy
        """
        try:
            logger.info("Orchestrator agent processing user input")
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are an orchestrator agent. Your role is to analyze the user's input and determine how it should be processed.
                
                Analyze the user's request and provide:
                1. The type of request (question, task, conversation, etc.)
                2. The complexity level (simple, medium, complex)
                3. Any specific instructions for the response agent
                4. Key topics or entities mentioned
                
                Be concise but thorough in your analysis."""),
                ("user", "{user_input}")
            ])
            
            # Get orchestrator analysis
            response = await self.llm.ainvoke(
                prompt.format(user_input=state["user_input"])
            )
            
            orchestrator_output = response.content if isinstance(response.content, str) else str(response.content)
            
            # Update state
            state["orchestrator_output"] = orchestrator_output
            state["current_step"] = "orchestrator_completed"
            state["messages"].append(AIMessage(content=f"Orchestrator Analysis: {orchestrator_output}"))
            
            logger.info("Orchestrator agent completed analysis")
            return state
            
        except Exception as e:
            logger.error(f"Error in orchestrator agent: {str(e)}")
            state["orchestrator_output"] = f"Orchestrator error: {str(e)}"
            state["current_step"] = "orchestrator_error"
            return state
    
    async def response_agent(self, state: AgentState) -> AgentState:
        """
        Response agent that generates the final response based on orchestrator analysis
        """
        try:
            logger.info("Response agent generating final response")
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a response agent. Based on the orchestrator's analysis, generate a helpful and appropriate response to the user's input.
                
                Use the orchestrator's analysis to inform your response:
                - Consider the request type and complexity
                - Follow any specific instructions provided
                - Address the key topics mentioned
                
                Provide a clear, helpful, and engaging response."""),
                ("user", "Original user input: {user_input}"),
                ("assistant", "Orchestrator analysis: {orchestrator_output}"),
                ("user", "Now provide your final response to the original user input.")
            ])
            
            # Generate final response
            response = await self.llm.ainvoke(
                prompt.format(
                    user_input=state["user_input"],
                    orchestrator_output=state["orchestrator_output"]
                )
            )
            
            final_response = response.content if isinstance(response.content, str) else str(response.content)
            
            # Update state
            state["final_response"] = final_response
            state["current_step"] = "response_completed"
            state["messages"].append(AIMessage(content=final_response))
            
            logger.info("Response agent completed final response")
            return state
            
        except Exception as e:
            logger.error(f"Error in response agent: {str(e)}")
            state["final_response"] = f"Response agent error: {str(e)}"
            state["current_step"] = "response_error"
            return state
    
    async def process(self, user_input: str) -> Dict[str, Any]:
        """
        Process user input through the agent graph
        """
        try:
            # Initialize state
            initial_state = AgentState(
                messages=[HumanMessage(content=user_input)],
                user_input=user_input,
                orchestrator_output="",
                final_response="",
                current_step="starting"
            )
            
            # Run the graph
            result = await self.graph.ainvoke(initial_state)
            
            return {
                "final_response": result["final_response"],
                "orchestrator_output": result["orchestrator_output"],
                "current_step": result["current_step"],
                "messages": [msg.content if hasattr(msg, 'content') else str(msg) for msg in result["messages"]]
            }
            
        except Exception as e:
            logger.error(f"Error processing through agent graph: {str(e)}")
            return {
                "final_response": f"Error processing request: {str(e)}",
                "orchestrator_output": "",
                "current_step": "error",
                "messages": []
            }


class Agent:
    def __init__(self):
        self.agents = {}
        # Initialize Azure OpenAI client for backward compatibility
        self.llm = AzureChatOpenAI(
            azure_deployment="gpt-4.1-mini",  # Update this to match your deployment name
            api_version="2025-01-01-preview",
        )
        # Initialize the agent graph
        self.agent_graph = AgentGraph()


def get_agent() -> Agent:
    """Dependency injection factory for Agent instance"""
    return Agent()
