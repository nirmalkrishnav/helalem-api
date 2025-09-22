"""
Test script for the language validation functionality
"""
import asyncio
import sys
import os

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.modules.agent.agent import Agent


async def test_language_validation():
    """Test the language validation functionality"""
    print("Testing Language Validation...")
    
    # Create an agent instance
    agent = Agent()
    
    # Test cases for language validation
    test_cases = [
        {
            "name": "Valid English input",
            "user_input": "Hello, how are you?",
            "role": "teacher",
            "language": "hindi",
            "expected_to_pass": True
        },
        {
            "name": "Valid Hindi in English characters",
            "user_input": "Namaste, aap kaise hain?",
            "role": "teacher",
            "language": "hindi",
            "expected_to_pass": True
        },
        {
            "name": "Invalid - Spanish input when expecting Hindi",
            "user_input": "Hola, ¿cómo estás?",
            "role": "teacher",
            "language": "hindi",
            "expected_to_pass": False
        },
        {
            "name": "Invalid - Arabic script",
            "user_input": "مرحبا، كيف حالك؟",
            "role": "friend",
            "language": "arabic",
            "expected_to_pass": False
        },
        {
            "name": "Valid Arabic in English characters",
            "user_input": "Marhaba, kayf halak?",
            "role": "friend",
            "language": "arabic",
            "expected_to_pass": True
        },
        {
            "name": "Invalid - French input when expecting Spanish",
            "user_input": "Bonjour, comment allez-vous?",
            "role": "doctor",
            "language": "spanish",
            "expected_to_pass": False
        },
        {
            "name": "Valid Spanish in English characters",
            "user_input": "Hola, como estas?",
            "role": "doctor",
            "language": "spanish",
            "expected_to_pass": True
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"Test Case {i}: {test_case['name']}")
        print(f"User Input: {test_case['user_input']}")
        print(f"Role: {test_case['role']}")
        print(f"Language: {test_case['language']}")
        print(f"Expected to pass validation: {test_case['expected_to_pass']}")
        print("-" * 80)
        
        try:
            # Process through the role-playing agent graph
            result = await agent.process_role_playing_message(
                test_case['user_input'],
                test_case['role'],
                test_case['language']
            )
            
            # Check if it was routed to language error
            is_language_error = result['current_step'] == 'language_error_completed'
            validation_passed = not is_language_error
            
            print(f"Validation Result: {'PASSED' if validation_passed else 'FAILED'}")
            print(f"Current Step: {result['current_step']}")
            print(f"Final Response: {result['final_response']}")
            
            # Check if the result matches expectation
            if validation_passed == test_case['expected_to_pass']:
                print("✅ Test PASSED - Result matches expectation")
            else:
                print("❌ Test FAILED - Result does not match expectation")
                print(f"   Expected validation to {'pass' if test_case['expected_to_pass'] else 'fail'}")
                print(f"   But validation {'passed' if validation_passed else 'failed'}")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")


async def test_error_message_languages():
    """Test that error messages are generated in the correct target languages"""
    print("\n" + "="*80)
    print("TESTING ERROR MESSAGES IN DIFFERENT LANGUAGES")
    print("="*80)
    
    agent = Agent()
    
    # Test cases with invalid inputs to trigger error messages
    error_test_cases = [
        {
            "language": "hindi",
            "invalid_input": "Bonjour comment allez-vous",  # French input
            "role": "teacher"
        },
        {
            "language": "spanish", 
            "invalid_input": "Guten Tag wie geht es",  # German input
            "role": "doctor"
        },
        {
            "language": "arabic",
            "invalid_input": "Konnichiwa genki desu ka",  # Japanese input
            "role": "friend"
        },
        {
            "language": "french",
            "invalid_input": "Namaste kaise hain aap",  # Hindi input
            "role": "guide"
        }
    ]
    
    for i, test_case in enumerate(error_test_cases, 1):
        print(f"\nError Test {i}:")
        print(f"Target Language: {test_case['language']}")
        print(f"Invalid Input: {test_case['invalid_input']}")
        print(f"Role: {test_case['role']}")
        print("-" * 40)
        
        try:
            result = await agent.process_role_playing_message(
                test_case['invalid_input'],
                test_case['role'],
                test_case['language']
            )
            
            if result['current_step'] == 'language_error_completed':
                print(f"✅ Error message in {test_case['language']}: {result['final_response']}")
            else:
                print(f"❌ Expected language error but got: {result['current_step']}")
                print(f"   Response: {result['final_response']}")
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")


async def test_valid_conversations():
    """Test some valid conversations to ensure normal flow still works"""
    print("\n" + "="*80)
    print("TESTING VALID CONVERSATIONS")
    print("="*80)
    
    agent = Agent()
    
    valid_test_cases = [
        {
            "user_input": "Hello teacher, can you help me?",
            "role": "teacher",
            "language": "hindi"
        },
        {
            "user_input": "Namaste, main Hindi seekhna chahta hun",
            "role": "teacher", 
            "language": "hindi"
        },
        {
            "user_input": "Doctor, I have a headache",
            "role": "doctor",
            "language": "spanish"
        }
    ]
    
    for i, test_case in enumerate(valid_test_cases, 1):
        print(f"\nValid Test {i}:")
        print(f"Input: {test_case['user_input']}")
        print(f"Role: {test_case['role']}")
        print(f"Language: {test_case['language']}")
        print("-" * 40)
        
        try:
            result = await agent.process_role_playing_message(
                test_case['user_input'],
                test_case['role'],
                test_case['language']
            )
            
            if result['current_step'] == 'response_completed':
                print(f"✅ Valid conversation response: {result['final_response']}")
            else:
                print(f"❌ Unexpected step: {result['current_step']}")
                print(f"   Response: {result['final_response']}")
                
        except Exception as e:
            print(f"❌ Error: {str(e)}")


async def main():
    """Run all language validation tests"""
    print("Starting Language Validation Tests...")
    
    await test_language_validation()
    await test_error_message_languages()
    await test_valid_conversations()
    
    print("\n" + "="*80)
    print("All language validation tests completed!")
    print("="*80)


if __name__ == "__main__":
    # Run the test
    asyncio.run(main())