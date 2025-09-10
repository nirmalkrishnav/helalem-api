# Agent Graph Implementation

This implementation creates an agent graph workflow using LangGraph with the specified flow:
**start -> orchestrator_agent -> response_agent -> end**

## Architecture Overview

### 1. AgentGraph Class
The main class that orchestrates the workflow using LangGraph's StateGraph.

### 2. AgentState
A TypedDict that maintains the state throughout the graph execution:
- `messages`: List of conversation messages
- `user_input`: Original user input
- `orchestrator_output`: Analysis from the orchestrator agent
- `final_response`: Final response from the response agent
- `current_step`: Current processing step

### 3. Workflow Nodes

#### Orchestrator Agent
- **Purpose**: Analyzes user input and determines processing strategy
- **Responsibilities**:
  - Identifies request type (question, task, conversation, etc.)
  - Determines complexity level (simple, medium, complex)
  - Provides instructions for the response agent
  - Extracts key topics and entities

#### Response Agent
- **Purpose**: Generates the final response based on orchestrator analysis
- **Responsibilities**:
  - Uses orchestrator analysis to inform response generation
  - Considers request type and complexity
  - Follows specific instructions from orchestrator
  - Provides clear, helpful, and engaging responses

## API Endpoints

### 1. `/agent/conversation` (POST)
Simple conversation endpoint that bypasses the graph for direct LLM interaction.

**Request:**
```json
{
  "user_input": "Hello, how can you help me?"
}
```

**Response:**
```json
{
  "response": "Hello! I'm here to help you with your questions."
}
```

### 2. `/agent/graph` (POST)
Process user input through the complete agent graph workflow.

**Request:**
```json
{
  "user_input": "What is the capital of France and why is it important?"
}
```

**Response:**
```json
{
  "final_response": "Paris is the capital of France...",
  "orchestrator_output": "Analysis: This is a factual question with educational intent...",
  "current_step": "response_completed",
  "messages": [
    "What is the capital of France and why is it important?",
    "Orchestrator Analysis: This is a factual question with educational intent...",
    "Paris is the capital of France..."
  ]
}
```

## Usage Examples

### Using the API

1. **Start your FastAPI server:**
```bash
uvicorn src.main:app --reload
```

2. **Test the graph endpoint:**
```bash
curl -X POST "http://localhost:8000/agent/graph" \
  -H "Content-Type: application/json" \
  -d '{"user_input": "Explain machine learning to me"}'
```

### Programmatic Usage

```python
from src.modules.agent.agent import Agent

async def example():
    agent = Agent()
    result = await agent.agent_graph.process("Your question here")
    print(result["final_response"])
```

## Flow Diagram

```
┌─────────┐    ┌──────────────────┐    ┌────────────────┐    ┌─────┐
│  START  │───▶│ Orchestrator     │───▶│ Response       │───▶│ END │
│         │    │ Agent            │    │ Agent          │    │     │
└─────────┘    │                  │    │                │    └─────┘
               │ - Analyzes input │    │ - Generates    │
               │ - Determines     │    │   final        │
               │   strategy       │    │   response     │
               │ - Provides       │    │ - Uses         │
               │   instructions   │    │   orchestrator │
               └──────────────────┘    │   analysis     │
                                       └────────────────┘
```

## Benefits of This Approach

1. **Separation of Concerns**: Orchestrator handles analysis, Response agent handles generation
2. **Flexibility**: Easy to modify either agent's behavior independently
3. **Scalability**: Can easily add more agents to the workflow
4. **Observability**: Complete state tracking through the workflow
5. **Error Handling**: Robust error handling at each step

## Environment Variables

Make sure you have the following environment variables set for Azure OpenAI:

```bash
AZURE_OPENAI_ENDPOINT=your_endpoint
AZURE_OPENAI_API_KEY=your_api_key
```

## Testing

Run the test script to verify the implementation:

```bash
python test_agent_graph.py
```

This will test the agent graph with a sample input and display the orchestrator analysis and final response.
