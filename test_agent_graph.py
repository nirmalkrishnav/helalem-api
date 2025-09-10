"""
Test script for the agent graph functionality
"""
import asyncio
import sys
import os

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.modules.agent.agent import Agent


async def test_agent_graph():
    """Test the agent graph functionality"""
    print("Testing Agent Graph...")
    
    # Create an agent instance
    agent = Agent()
    
    # Test input
    test_input = "What is the capital of France and can you explain why it's important?"
    
    print(f"\nUser Input: {test_input}")
    print("\n" + "="*50)
    
    try:
        # Process through the agent graph
        result = await agent.agent_graph.process(test_input)
        
        print(f"\nOrchestrator Output:")
        print(result["orchestrator_output"])
        print("\n" + "-"*30)
        
        print(f"\nFinal Response:")
        print(result["final_response"])
        print("\n" + "-"*30)
        
        print(f"\nCurrent Step: {result['current_step']}")
        
        print(f"\nAll Messages:")
        for i, message in enumerate(result["messages"], 1):
            print(f"{i}. {message}")
            
    except Exception as e:
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    # Run the test
    asyncio.run(test_agent_graph())
