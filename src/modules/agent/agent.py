from typing import List, TypedDict, Union, Dict, Any
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
import logging

from src.modules.agent.Scenario import getLesson
from .role_characteristics import RoleCharacteristicsMapping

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
    role: str  # The role the agent should play (e.g., "teacher", "doctor", "friend")
    language: (
        str  # The target language for responses (e.g., "hindi", "spanish", "arabic")
    )
    language_valid: bool  # Whether the user input is in the expected language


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
        workflow.add_node("language_error_agent", self.language_error_agent)

        # Define conditional routing function
        def route_after_orchestrator(state: AgentState) -> str:
            """Route to appropriate agent based on language validation"""
            if not state.get("language_valid", True):
                return "language_error_agent"
            return "response_agent"

        # Define the graph flow with conditional routing
        workflow.set_entry_point("orchestrator_agent")
        workflow.add_conditional_edges(
            "orchestrator_agent",
            route_after_orchestrator,
            {
                "response_agent": "response_agent",
                "language_error_agent": "language_error_agent",
            },
        )
        workflow.add_edge("response_agent", END)
        workflow.add_edge("language_error_agent", END)

        return workflow.compile()

    async def orchestrator_agent(self, state: AgentState) -> AgentState:
        """
        Orchestrator agent that analyzes the user input and determines the processing strategy
        """
        try:
            logger.info("Orchestrator agent processing user input")

            # Check if this is a role-playing scenario
            is_role_playing = state.get("role") and state.get("language")

            if is_role_playing:
                # First, validate if the user input is in the expected language (English characters)
                language_validation_prompt = ChatPromptTemplate.from_messages(
                    [
                        (
                            "system",
                            """You are a language validator. Your task is to determine if the user's input is written in English characters and appears to be in {language} language context.
                    
                    VALIDATION RULES:
                    1. Accept if the text is in English characters and contains {language} words/phrases
                    2. Reject if the text is in plain English
                    3. Reject if the text contains non-English scripts (Arabic, Devanagari, Chinese, etc.)
                    4. Reject if the text appears to be in a different language than {language} or English
                    
                    Respond with ONLY "VALID" or "INVALID" - no other text.""",
                        ),
                        ("user", "{user_input}"),
                    ]
                )

                validation_response = await self.llm.ainvoke(
                    language_validation_prompt.format(
                        user_input=state["user_input"], language=state["language"]
                    )
                )

                validation_content = (
                    validation_response.content
                    if isinstance(validation_response.content, str)
                    else str(validation_response.content)
                )
                validation_result = validation_content.strip().upper()
                state["language_valid"] = validation_result == "VALID"

                if not state["language_valid"]:
                    # Language validation failed - will route to error agent
                    state["orchestrator_output"] = (
                        f"Language validation failed. User input not in expected format for {state['language']}."
                    )
                    state["current_step"] = "language_validation_failed"
                    state["messages"].append(
                        AIMessage(
                            content=f"Language Validation: FAILED - {state['orchestrator_output']}"
                        )
                    )
                    logger.info("Language validation failed - routing to error agent")
                    return state

                # Language validation passed - proceed with normal analysis
                prompt = ChatPromptTemplate.from_messages(
                    [
                        (
                            "system",
                            """You are an orchestrator agent for a role-playing AI assistant. 
                    
                    The AI will be playing the role of: {role}
                    The AI should respond in: {language} (written in English characters/transliteration)
            
                    Analyze the user's input and provide:
                    1. The type of request (question, task, conversation, etc.)
                    2. The complexity level (simple, medium, complex)
                    3. Specific instructions for the response agent on how to stay in character as {role}
                    4. Guidance on how to respond authentically in {language} culture and language patterns
                    5. Key topics or entities mentioned that are relevant to the {role}
                    6. IMPORTANT: Reminder to use gender-neutral language when addressing the user
                    
                    Be concise but thorough in your analysis, focusing on role-playing authenticity and gender neutrality.""",
                        ),
                        ("user", "{user_input}"),
                    ]
                )

                response = await self.llm.ainvoke(
                    prompt.format(
                        user_input=state["user_input"],
                        role=state["role"],
                        language=state["language"],
                    )
                )
            else:
                # Standard conversation - no language validation needed
                state["language_valid"] = True
                prompt = ChatPromptTemplate.from_messages(
                    [
                        (
                            "system",
                            """You are an orchestrator agent. Your role is to analyze the user's input and determine how it should be processed.
                    
                    Analyze the user's request and provide:
                    1. The type of request (question, task, conversation, etc.)
                    2. The complexity level (simple, medium, complex)
                    3. Any specific instructions for the response agent
                    4. Key topics or entities mentioned
                    
                    Be concise but thorough in your analysis.""",
                        ),
                        ("user", "{user_input}"),
                    ]
                )

                response = await self.llm.ainvoke(
                    prompt.format(user_input=state["user_input"])
                )

            orchestrator_output = (
                response.content
                if isinstance(response.content, str)
                else str(response.content)
            )

            # Update state
            state["orchestrator_output"] = orchestrator_output
            state["current_step"] = "orchestrator_completed"
            state["messages"].append(
                AIMessage(content=f"Orchestrator Analysis: {orchestrator_output}")
            )

            logger.info("Orchestrator agent completed analysis")
            return state

        except Exception as e:
            logger.error(f"Error in orchestrator agent: {str(e)}")
            state["orchestrator_output"] = f"Orchestrator error: {str(e)}"
            state["current_step"] = "orchestrator_error"
            state["language_valid"] = True  # Default to valid on error
            return state

    async def language_error_agent(self, state: AgentState) -> AgentState:
        """
        Language error agent that responds when user input is in wrong language format
        """
        try:
            logger.info("Language error agent generating error response")

            # Create "Sorry, what did you say?" message in the target language
            error_prompt = ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        """You are a language error handler. The user sent a message in the wrong language format.
                
                Generate a polite "Sorry, what did you say?" message in {language} language.
                
                IMPORTANT:
                - Write the response in {language} using ONLY English/Latin characters (transliteration)
                - Do NOT use native script
                - Keep it short and polite
                - Examples:
                  - Hindi: "Maaf kijiye, aapne kya kaha?"
                  - Spanish: "Perdón, ¿qué dijiste?"
                  - Arabic: "Aasif, madha qult?"
                
                Respond ONLY with the translated phrase, nothing else.""",
                    ),
                    ("user", "Generate the error message"),
                ]
            )

            response = await self.llm.ainvoke(
                error_prompt.format(language=state["language"])
            )

            error_response = (
                response.content
                if isinstance(response.content, str)
                else str(response.content)
            )

            # Update state with error response
            state["final_response"] = error_response
            state["current_step"] = "language_error_completed"
            state["messages"].append(AIMessage(content=error_response))

            logger.info("Language error agent completed error response")
            return state

        except Exception as e:
            logger.error(f"Error in language error agent: {str(e)}")
            # Fallback error message in English
            fallback_message = "Sorry, what did you say?"
            state["final_response"] = fallback_message
            state["current_step"] = "language_error_failed"
            state["messages"].append(AIMessage(content=fallback_message))
            return state

    async def response_agent(self, state: AgentState) -> AgentState:
        """
        Response agent that generates the final response based on orchestrator analysis
        """
        import json  # Import json module for role-playing response parsing

        try:
            logger.info("Response agent generating final response")

            # Check if this is a role-playing scenario
            is_role_playing = state.get("role") and state.get("language")

            if is_role_playing:
                # Get role characteristics for enhanced behavior
                role_characteristics = (
                    RoleCharacteristicsMapping.get_role_characteristics(state["role"])
                )
                role_behavior_prompt = ""

                if role_characteristics:
                    role_behavior_prompt = (
                        RoleCharacteristicsMapping.get_role_behavior_prompt(
                            state["role"]
                        )
                    )

                    # Check if small talk should be included
                    include_small_talk = (
                        RoleCharacteristicsMapping.should_include_small_talk(
                            state["role"]
                        )
                    )
                    include_greeting = (
                        RoleCharacteristicsMapping.should_include_greeting(
                            state["role"]
                        )
                    )

                    interaction_guidance = f"""
DYNAMIC INTERACTION ADJUSTMENTS:
- Include Small Talk: {'YES' if include_small_talk else 'NO'}
- Include Greeting: {'YES' if include_greeting else 'NO'}
"""
                else:
                    interaction_guidance = "\nNo specific role characteristics found. Use general role-playing behavior."

                scenario = getLesson()
                prompt = ChatPromptTemplate.from_messages(
                    [
                        (
                            "system",
                            """You are a role-playing AI assistant. You must stay in character as: {role}
                    
                    {role_behavior_prompt}
                    
                    {interaction_guidance}
                    
                    Scenario: {scenario}


                    IMPORTANT LANGUAGE INSTRUCTIONS:
                    - You must respond in {language} language
                    - Write your {language} response using English/Latin characters (transliteration)
                    - Do NOT use native script, only English letters
                    - Keep the grammar, sentence structure, and expressions authentic to {language}
                    - Include common greetings, expressions, and cultural references appropriate for {language}
                    
                
                    RESPONSE FORMAT:
                    You MUST respond with a valid JSON object in this exact format:
                    {{"message": "your response in {language} using English characters", "translation": "complete English translation of your response"}}
                    
                    EXAMPLES:
                    - Hindi: {{"message": "Namaste dost! Main aapka teacher hun. Aap kaise hain?", "translation": "Hello friend! I am your teacher. How are you?"}}
                    - Spanish: {{"message": "¡Hola amigo! Soy tu doctor. ¿Cómo te sientes?", "translation": "Hello friend! I am your doctor. How do you feel?"}}
                    - Arabic: {{"message": "Marhaba sadiq! Ana tabibak. Kayf halak?", "translation": "Hello friend! I am your doctor. How are you?"}}
                    
                    CHARACTER GUIDELINES:
                    - Fully embody the role of {role} with the specific characteristics provided above
                    - Use appropriate tone, vocabulary, and mannerisms for this role
                    - Stay consistent with the character throughout the conversation
                    - Consider cultural context of both the role and the language
                    - Follow the dynamic interaction adjustments for small talk and greetings
                    
                    Use the orchestrator's analysis to inform your response, but always prioritize staying in character and using the target language correctly.
                    
                    CRITICAL: Your response must be ONLY the JSON object, nothing else.""",
                        ),
                        ("user", "Original user input: {user_input}"),
                        ("assistant", "Orchestrator analysis: {orchestrator_output}"),
                        (
                            "user",
                            "Now provide your final response as {role} in {language} (written in English characters) as a JSON object with message and translation fields.",
                        ),
                    ]
                )

                response = await self.llm.ainvoke(
                    prompt.format(
                        user_input=state["user_input"],
                        orchestrator_output=state["orchestrator_output"],
                        role=state["role"],
                        language=state["language"],
                        role_behavior_prompt=role_behavior_prompt,
                        interaction_guidance=interaction_guidance,
                    )
                )
            else:
                prompt = ChatPromptTemplate.from_messages(
                    [
                        (
                            "system",
                            """You are a response agent. Based on the orchestrator's analysis, generate a helpful and appropriate response to the user's input.
                    
                    Use the orchestrator's analysis to inform your response:
                    - Consider the request type and complexity
                    - Follow any specific instructions provided
                    - Address the key topics mentioned
                    
                    Provide a clear, helpful, and engaging response.""",
                        ),
                        ("user", "Original user input: {user_input}"),
                        ("assistant", "Orchestrator analysis: {orchestrator_output}"),
                        (
                            "user",
                            "Now provide your final response to the original user input.",
                        ),
                    ]
                )

                response = await self.llm.ainvoke(
                    prompt.format(
                        user_input=state["user_input"],
                        orchestrator_output=state["orchestrator_output"],
                    )
                )

            final_response = (
                response.content
                if isinstance(response.content, str)
                else str(response.content)
            )

            # For role-playing responses, try to parse JSON format
            if is_role_playing:
                try:
                    # Try to parse the response as JSON
                    parsed_response = json.loads(final_response)
                    if (
                        isinstance(parsed_response, dict)
                        and "message" in parsed_response
                        and "translation" in parsed_response
                    ):
                        # Valid JSON format, keep as is
                        final_response = json.dumps(parsed_response, ensure_ascii=False)
                    else:
                        # Invalid JSON structure, wrap in error format
                        final_response = json.dumps(
                            {
                                "message": final_response,
                                "translation": "Unable to provide translation due to formatting error",
                            },
                            ensure_ascii=False,
                        )
                except json.JSONDecodeError:
                    # Not valid JSON, wrap the response in JSON format
                    final_response = json.dumps(
                        {
                            "message": final_response,
                            "translation": "Unable to provide translation due to parsing error",
                        },
                        ensure_ascii=False,
                    )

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
                current_step="starting",
                role="",  # Default empty role for standard conversations
                language="",  # Default empty language for standard conversations
                language_valid=True,  # Default to valid for standard conversations
            )

            # Run the graph
            result = await self.graph.ainvoke(initial_state)

            return {
                "final_response": result["final_response"],
                "orchestrator_output": result["orchestrator_output"],
                "current_step": result["current_step"],
                "messages": [
                    msg.content if hasattr(msg, "content") else str(msg)
                    for msg in result["messages"]
                ],
            }

        except Exception as e:
            logger.error(f"Error processing through agent graph: {str(e)}")
            return {
                "final_response": f"Error processing request: {str(e)}",
                "orchestrator_output": "",
                "current_step": "error",
                "messages": [],
            }

    async def process_role_playing(
        self, user_input: str, role: str, language: str
    ) -> Dict[str, Any]:
        """
        Process user input through the agent graph with role-playing functionality
        """
        try:
            # Initialize state with role and language
            initial_state = AgentState(
                messages=[HumanMessage(content=user_input)],
                user_input=user_input,
                orchestrator_output="",
                final_response="",
                current_step="starting",
                role=role,
                language=language,
                language_valid=False,  # Will be validated by orchestrator
            )

            # Run the graph
            result = await self.graph.ainvoke(initial_state)

            return {
                "final_response": result["final_response"],
                "orchestrator_output": result["orchestrator_output"],
                "current_step": result["current_step"],
                "messages": [
                    msg.content if hasattr(msg, "content") else str(msg)
                    for msg in result["messages"]
                ],
                "role": result["role"],
                "language": result["language"],
            }

        except Exception as e:
            logger.error(
                f"Error processing role-playing request through agent graph: {str(e)}"
            )
            return {
                "final_response": f"Error processing request: {str(e)}",
                "orchestrator_output": "",
                "current_step": "error",
                "messages": [],
                "role": role,
                "language": language,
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

    async def process_message(self, user_input: str) -> Dict[str, Any]:
        """
        Process a standard message through the agent graph
        """
        return await self.agent_graph.process(user_input)

    async def process_role_playing_message(
        self, user_input: str, role: str, language: str
    ) -> Dict[str, Any]:
        """
        Process a role-playing message through the agent graph

        Args:
            user_input: The user's message
            role: The role the agent should play (e.g., "teacher", "doctor", "friend")
            language: The target language for responses (e.g., "hindi", "spanish", "arabic")

        Returns:
            Dictionary containing the response and metadata
        """
        return await self.agent_graph.process_role_playing(user_input, role, language)


def get_agent() -> Agent:
    """Dependency injection factory for Agent instance"""
    return Agent()
