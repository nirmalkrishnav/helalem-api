"""
Test script for the role-playing agent functionality
"""
import asyncio
import sys
import os

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.modules.agent.agent import Agent


async def test_role_playing():
    """Test the role-playing functionality"""
    print("Testing Role-Playing Agent...")
    
    # Create an agent instance
    agent = Agent()
    
    # Test cases
    test_cases = [
        {
            "user_input": "Hello, how are you?",
            "role": "teacher",
            "language": "hindi"
        },
        {
            "user_input": "What is the weather like today?",
            "role": "doctor",
            "language": "spanish"
        },
        {
            "user_input": "Can you help me with my homework?",
            "role": "friend",
            "language": "arabic"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"Test Case {i}:")
        print(f"User Input: {test_case['user_input']}")
        print(f"Role: {test_case['role']}")
        print(f"Language: {test_case['language']}")
        print("-" * 60)
        
        try:
            # Process through the role-playing agent graph
            result = await agent.process_role_playing_message(
                test_case['user_input'],
                test_case['role'],
                test_case['language']
            )
            
            print(f"Final Response: {result['final_response']}")
            print(f"Current Step: {result['current_step']}")
            print(f"Role: {result['role']}")
            print(f"Language: {result['language']}")
            
        except Exception as e:
            print(f"Error: {str(e)}")


async def test_standard_vs_role_playing():
    """Compare standard agent vs role-playing agent responses"""
    print("\n" + "="*60)
    print("COMPARISON: Standard vs Role-Playing")
    print("="*60)
    
    agent = Agent()
    test_input = "Hello, how are you doing today?"
    
    # Standard response
    print("\nStandard Agent Response:")
    print("-" * 30)
    try:
        standard_result = await agent.process_message(test_input)
        print(f"Response: {standard_result['final_response']}")
    except Exception as e:
        print(f"Error: {str(e)}")
    
    # Role-playing response
    print("\nRole-Playing Agent Response (Hindi Teacher):")
    print("-" * 30)
    try:
        rp_result = await agent.process_role_playing_message(
            test_input, 
            "teacher", 
            "hindi"
        )
        print(f"Response: {rp_result['final_response']}")
        print(f"Role: {rp_result['role']}")
        print(f"Language: {rp_result['language']}")
    except Exception as e:
        print(f"Error: {str(e)}")


async def main():
    """Run all tests"""
    print("Starting Role-Playing Agent Tests...")
    
    await test_role_playing()
    await test_standard_vs_role_playing()
    
    print("\n" + "="*60)
    print("All tests completed!")


if __name__ == "__main__":
    # Run the test
    asyncio.run(main())