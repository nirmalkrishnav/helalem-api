"""
Test script for the JSON response format in role-playing conversations
"""
import asyncio
import sys
import os
import json

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.modules.agent.agent import Agent


async def test_json_response_format():
    """Test that responses are returned in proper JSON format"""
    print("Testing JSON Response Format...")
    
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
            
            final_response = result['final_response']
            print(f"Raw Response: {final_response}")
            
            # Try to parse the JSON response
            try:
                parsed_json = json.loads(final_response)
                
                if isinstance(parsed_json, dict) and "message" in parsed_json and "translation" in parsed_json:
                    print("✅ PASS: Valid JSON format with required fields")
                    print(f"   Message: {parsed_json['message']}")
                    print(f"   Translation: {parsed_json['translation']}")
                    
                    # Check if message is in target language format
                    message = parsed_json['message']
                    translation = parsed_json['translation']
                    
                    if message and translation:
                        print("✅ PASS: Both message and translation are non-empty")
                    else:
                        print("❌ FAIL: Message or translation is empty")
                        
                else:
                    print("❌ FAIL: JSON missing required fields 'message' and 'translation'")
                    print(f"   Available fields: {list(parsed_json.keys()) if isinstance(parsed_json, dict) else 'Not a dict'}")
                
            except json.JSONDecodeError as e:
                print(f"❌ FAIL: Invalid JSON format - {str(e)}")
                print(f"   Response: {final_response}")
            
            print(f"Current Step: {result['current_step']}")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")


async def test_json_structure_validation():
    """Test specific JSON structure requirements"""
    print(f"\n{'='*80}")
    print("JSON STRUCTURE VALIDATION TEST")
    print("="*80)
    
    agent = Agent()
    
    test_case = {
        "user_input": "Hello, how are you?",
        "role": "teacher",
        "language": "hindi"
    }
    
    print(f"Testing JSON structure requirements...")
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
        
        final_response = result['final_response']
        print(f"Response: {final_response}")
        
        # Detailed JSON validation
        try:
            parsed = json.loads(final_response)
            
            # Check structure
            checks = [
                ("Is dictionary", isinstance(parsed, dict)),
                ("Has 'message' field", "message" in parsed),
                ("Has 'translation' field", "translation" in parsed),
                ("Message is string", isinstance(parsed.get("message"), str)),
                ("Translation is string", isinstance(parsed.get("translation"), str)),
                ("Message not empty", bool(parsed.get("message", "").strip())),
                ("Translation not empty", bool(parsed.get("translation", "").strip())),
                ("Only 2 fields", len(parsed) == 2)
            ]
            
            print("\nJSON Structure Validation:")
            all_passed = True
            for check_name, check_result in checks:
                status = "✅ PASS" if check_result else "❌ FAIL"
                print(f"   {check_name}: {status}")
                if not check_result:
                    all_passed = False
            
            if all_passed:
                print("\n🎉 ALL CHECKS PASSED: Perfect JSON structure!")
            else:
                print("\n⚠️  SOME CHECKS FAILED: JSON structure needs improvement")
                
        except json.JSONDecodeError as e:
            print(f"❌ JSON Parsing Error: {str(e)}")
            
    except Exception as e:
        print(f"❌ Test Error: {str(e)}")


async def test_language_error_format():
    """Test that language errors don't return JSON format"""
    print(f"\n{'='*80}")
    print("LANGUAGE ERROR FORMAT TEST")
    print("="*80)
    
    agent = Agent()
    
    # Test case that should trigger language error
    test_case = {
        "user_input": "¿Cómo estás?",  # Spanish when expecting Hindi
        "role": "teacher",
        "language": "hindi"
    }
    
    print(f"Testing language error response format...")
    print(f"Input: {test_case['user_input']} (Spanish)")
    print(f"Expected Language: {test_case['language']} (Hindi)")
    print("-" * 40)
    
    try:
        result = await agent.process_role_playing_message(
            test_case['user_input'],
            test_case['role'],
            test_case['language']
        )
        
        final_response = result['final_response']
        current_step = result['current_step']
        
        print(f"Response: {final_response}")
        print(f"Current Step: {current_step}")
        
        if current_step == "language_error_completed":
            print("✅ PASS: Correctly routed to language error")
            
            # Language error should NOT be JSON
            try:
                json.loads(final_response)
                print("❌ FAIL: Language error returned JSON (should be plain text)")
            except json.JSONDecodeError:
                print("✅ PASS: Language error correctly returned plain text")
        else:
            print(f"❌ FAIL: Expected language error but got: {current_step}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")


async def test_multiple_responses_consistency():
    """Test consistency of JSON format across multiple responses"""
    print(f"\n{'='*80}")
    print("JSON FORMAT CONSISTENCY TEST")
    print("="*80)
    
    agent = Agent()
    
    test_input = "Thank you for your help"
    role = "teacher"
    language = "hindi"
    
    print(f"Testing format consistency with:")
    print(f"Input: {test_input}")
    print(f"Role: {role}")
    print(f"Language: {language}")
    print("-" * 40)
    
    json_responses = []
    
    for i in range(3):
        try:
            result = await agent.process_role_playing_message(test_input, role, language)
            response = result['final_response']
            
            print(f"\nResponse {i+1}: {response}")
            
            # Try to parse JSON
            try:
                parsed = json.loads(response)
                json_responses.append(parsed)
                print(f"   ✅ Valid JSON with fields: {list(parsed.keys())}")
            except json.JSONDecodeError:
                print(f"   ❌ Invalid JSON format")
                
        except Exception as e:
            print(f"❌ Error in response {i+1}: {str(e)}")
    
    print(f"\n📊 Summary:")
    print(f"   Generated {len(json_responses)} valid JSON responses out of 3")
    
    if len(json_responses) == 3:
        # Check if all have same structure
        all_same_keys = all(set(resp.keys()) == {"message", "translation"} for resp in json_responses)
        print(f"   All responses have correct structure: {'✅ Yes' if all_same_keys else '❌ No'}")
    
    print(f"   Success rate: {len(json_responses)}/3 ({len(json_responses)/3*100:.1f}%)")


async def main():
    """Run all JSON format tests"""
    print("Starting JSON Response Format Tests...")
    
    await test_json_response_format()
    await test_json_structure_validation()
    await test_language_error_format()
    await test_multiple_responses_consistency()
    
    print("\n" + "="*80)
    print("JSON Response Format Tests Completed!")
    print("="*80)


if __name__ == "__main__":
    # Run the test
    asyncio.run(main())