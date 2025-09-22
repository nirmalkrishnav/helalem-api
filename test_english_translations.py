"""
Test script for the English translation feature in role-playing responses
"""
import asyncio
import sys
import os

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.modules.agent.agent import Agent


async def test_english_translations():
    """Test that responses include English translations in brackets"""
    print("Testing English Translation Feature...")
    
    # Create an agent instance
    agent = Agent()
    
    # Test cases for different languages
    test_cases = [
        {
            "name": "Hindi Teacher",
            "user_input": "Hello teacher, can you help me?",
            "role": "teacher",
            "language": "hindi"
        },
        {
            "name": "Spanish Doctor",
            "user_input": "I have a headache",
            "role": "doctor",
            "language": "spanish"
        },
        {
            "name": "Arabic Friend",
            "user_input": "What are you doing today?",
            "role": "friend",
            "language": "arabic"
        },
        {
            "name": "French Guide",
            "user_input": "Can you show me around?",
            "role": "guide",
            "language": "french"
        },
        {
            "name": "German Coach",
            "user_input": "I want to improve my skills",
            "role": "coach",
            "language": "german"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"Test Case {i}: {test_case['name']}")
        print(f"User Input: {test_case['user_input']}")
        print(f"Role: {test_case['role']}")
        print(f"Language: {test_case['language']}")
        print("-" * 80)
        
        try:
            # Process through the role-playing agent
            result = await agent.process_role_playing_message(
                test_case['user_input'],
                test_case['role'],
                test_case['language']
            )
            
            response = result['final_response']
            print(f"Response: {response}")
            
            # Check if response contains English translations in brackets
            has_brackets = '[' in response and ']' in response
            
            if has_brackets:
                print("✅ PASS: Response contains English translations in brackets")
                
                # Count bracket pairs
                bracket_count = response.count('[')
                print(f"   Number of translations: {bracket_count}")
                
                # Extract and display translations
                import re
                translations = re.findall(r'\[([^\]]+)\]', response)
                if translations:
                    print("   Translations found:")
                    for j, translation in enumerate(translations, 1):
                        print(f"      {j}. [{translation}]")
            else:
                print("❌ FAIL: Response does not contain English translations in brackets")
                print("   Expected format: 'Foreign text [English translation]'")
            
            print(f"Current Step: {result['current_step']}")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")


async def test_translation_accuracy():
    """Test specific phrases to check translation accuracy"""
    print(f"\n{'='*80}")
    print("TRANSLATION ACCURACY TEST")
    print("="*80)
    
    agent = Agent()
    
    # Test with a simple, predictable input
    test_case = {
        "user_input": "Hello, how are you?",
        "role": "teacher",
        "language": "hindi"
    }
    
    print(f"Testing simple greeting translation...")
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
        
        response = result['final_response']
        print(f"Full Response: {response}")
        
        # Extract translations
        import re
        translations = re.findall(r'\[([^\]]+)\]', response)
        
        if translations:
            print(f"\nExtracted English Translations:")
            for i, translation in enumerate(translations, 1):
                print(f"  {i}. {translation}")
        else:
            print("❌ No translations found in brackets")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")


async def test_format_consistency():
    """Test that the bracket format is consistent across multiple responses"""
    print(f"\n{'='*80}")
    print("FORMAT CONSISTENCY TEST")
    print("="*80)
    
    agent = Agent()
    
    # Test same input multiple times to check consistency
    test_input = "Thank you for your help"
    role = "teacher"
    language = "hindi"
    
    print(f"Testing format consistency with:")
    print(f"Input: {test_input}")
    print(f"Role: {role}")
    print(f"Language: {language}")
    print("-" * 40)
    
    responses = []
    
    for i in range(3):
        try:
            result = await agent.process_role_playing_message(test_input, role, language)
            response = result['final_response']
            responses.append(response)
            print(f"\nResponse {i+1}: {response}")
            
            # Check bracket format
            import re
            bracket_pattern = r'\[([^\]]+)\]'
            matches = re.findall(bracket_pattern, response)
            print(f"   Translations found: {len(matches)}")
            
        except Exception as e:
            print(f"❌ Error in response {i+1}: {str(e)}")
    
    print(f"\n📊 Summary:")
    print(f"   Generated {len(responses)} responses")
    all_have_brackets = all('[' in resp and ']' in resp for resp in responses)
    print(f"   All responses have brackets: {'✅ Yes' if all_have_brackets else '❌ No'}")


async def main():
    """Run all translation tests"""
    print("Starting English Translation Tests...")
    
    await test_english_translations()
    await test_translation_accuracy()
    await test_format_consistency()
    
    print("\n" + "="*80)
    print("English Translation Tests Completed!")
    print("="*80)


if __name__ == "__main__":
    # Run the test
    asyncio.run(main())