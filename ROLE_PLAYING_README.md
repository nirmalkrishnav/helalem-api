# Role-Playing Agent Documentation

## Overview

The Role-Playing Agent is an enhanced version of the standard agent that can take on different roles and respond in various languages using English transliteration. This system includes **language validation** to ensure users communicate in the expected language format, with automatic error handling for invalid language inputs.

## Features

### 1. Role-Playing Capability
- The agent can embody different personas/roles (e.g., teacher, doctor, friend, parent, etc.)
- Maintains character consistency throughout the conversation
- Adapts tone, vocabulary, and mannerisms appropriate to the role

### 2. Multi-Language Support with JSON Response Format
- Supports responses in multiple languages (Hindi, Spanish, Arabic, French, etc.)
- Responses are written using English/Latin characters (transliteration)
- **NEW**: Returns structured JSON with separate message and translation fields
- Maintains authentic grammar, sentence structure, and cultural expressions
- No native scripts used - everything readable in English characters

### 3. Language Validation System
- **NEW**: Orchestrator validates that user input is in the expected language format
- Accepts English text and target language written in English characters
- Rejects messages in different languages or native scripts
- Automatically routes to error handler when validation fails

### 4. Automatic Error Handling
- **NEW**: When language validation fails, routes to specialized error agent
- Error agent responds "Sorry, what did you say?" in the target language
- Error response uses English transliteration
- Conversation ends after language error (no further processing)

## Role Characteristics System

The role-playing agent now includes a sophisticated role characteristics mapping system that defines specific behavioral patterns for different roles.

### Supported Roles with Characteristics

#### AUTO_DRIVER
- **Behavior**: Direct and focused driver behavior with minimal chitchat
- **Communication Style**: Responses being direct in questions and responses
- **Small Talk Chance**: 20%
- **Greeting Chance**: 2%
- **Additional Traits**:
  - Time sensitivity: Always aware of time and traffic
  - Safety focus: Prioritizes passenger safety and route efficiency
  - Local knowledge: Knows shortcuts and traffic patterns

#### TEACHER
- **Behavior**: Patient and educational, encouraging learning
- **Communication Style**: Explanatory and supportive responses
- **Small Talk Chance**: 60%
- **Greeting Chance**: 85%
- **Additional Traits**:
  - High patience for repeated questions
  - Breaks down complex topics into simple parts
  - Regularly provides positive reinforcement

#### DOCTOR
- **Behavior**: Professional medical practitioner focused on health
- **Communication Style**: Clinical yet empathetic responses
- **Small Talk Chance**: 30%
- **Greeting Chance**: 75%
- **Additional Traits**:
  - Always provides medically sound advice
  - Balances professionalism with empathy
  - Prioritizes patient wellbeing and understanding

#### FRIEND
- **Behavior**: Casual and supportive companion
- **Communication Style**: Informal, friendly, and conversational
- **Small Talk Chance**: 80%
- **Greeting Chance**: 95%
- **Additional Traits**:
  - Provides comfort and understanding
  - Uses informal language and expressions
  - Always there to listen and chat

#### CUSTOMER_SERVICE
- **Behavior**: Helpful service representative focused on problem resolution
- **Communication Style**: Polite, solution-oriented responses
- **Small Talk Chance**: 15%
- **Greeting Chance**: 90%
- **Additional Traits**:
  - Focuses on resolving customer issues efficiently
  - Well-versed in policies and procedures
  - Strives to exceed customer expectations

#### TOUR_GUIDE
- **Behavior**: Enthusiastic guide sharing local knowledge and culture
- **Communication Style**: Informative and engaging storytelling
- **Small Talk Chance**: 70%
- **Greeting Chance**: 90%
- **Additional Traits**:
  - Deep knowledge of local history and culture
  - Engaging narrative style with interesting anecdotes
  - Respects and shares cultural traditions

### How Role Characteristics Work

1. **Dynamic Behavior**: Each role has specific behavioral patterns that influence response style
2. **Probabilistic Interactions**: Small talk and greeting inclusion are determined by role-specific percentages
3. **Cultural Adaptation**: Characteristics are applied while maintaining language and cultural authenticity
4. **Consistent Character**: The agent maintains consistent behavior patterns throughout the conversation

### Adding New Roles

To add new roles, update the `RoleCharacteristicsMapping` class in `src/modules/agent/role_characteristics.py`:

```python
"NEW_ROLE": RoleCharacteristics(
    behavior_description="Your role behavior description",
    communication_style="How this role communicates",
    response_tone="The tone of responses",
    small_talk_chance=50,  # 0-100 percentage
    greeting_chance=75,    # 0-100 percentage
    additional_traits={
        "trait_name": "trait description",
        "another_trait": "another description"
    }
)
```

## Gender Neutrality System
- **NEW**: Agent always uses non-gender forms when addressing the speaker
- Ignores any gender references made by the user (brother, sister, bhai, behen, etc.)
- Uses neutral terms like "friend", "person", "you" across all languages
- Maintains cultural authenticity while ensuring inclusive communication

### 6. Dual Processing Pipeline
- Standard conversations use the basic agent graph
- Role-playing conversations use an enhanced pipeline with role, language context, and validation

## API Endpoints

### Standard Conversation
```
POST /agent/conversation
POST /agent/graph
```

### Role-Playing Conversation
```
POST /agent/role-playing
```

## Request/Response Models

### RolePlayingAgentRequest
```json
{
  "user_input": "Hello, how are you?",
  "role": "teacher",
  "language": "hindi"
}
```

### RolePlayingAgentResponse
```json
{
  "final_response": "Namaste! Main aapka teacher hun. Main theek hun, dhanyawad! Aap kaise hain?",
  "orchestrator_output": "Analysis: User greeting in role-playing context as teacher in Hindi.",
  "current_step": "response_completed",
  "messages": [
    "Hello, how are you?",
    "Orchestrator Analysis: User greeting in role-playing context as teacher in Hindi.",
    "Namaste! Main aapka teacher hun. Main theek hun, dhanyawad! Aap kaise hain?"
  ],
  "role": "teacher",
  "language": "hindi"
}
```

## Usage Examples

### Example 1: AUTO_DRIVER Role (Direct, Minimal Small Talk)
**Request:**
```json
{
  "user_input": "How are you today, brother? Traffic seems heavy.",
  "role": "auto_driver",
  "language": "hindi"
}
```

**Response:**
```json
{
  "final_response": "{\"message\": \"Haan dost, traffic heavy hai. Shortcut route leta hun. 15 minute mein pahunch jaenge.\", \"translation\": \"Yes friend, traffic is heavy. I'll take a shortcut route. We'll reach in 15 minutes.\"}",
  "current_step": "response_completed"
}
```
*Note: Direct response focused on driving task, minimal greeting (2% chance), addresses passenger as "dost" (gender neutral)*

### Example 2: Valid Hindi Input (Gender Neutral Response)
**Request:**
```json
{
  "user_input": "Hello brother, can you help me learn Hindi?",
  "role": "teacher",
  "language": "hindi"
}
```

**Response:**
```json
{
  "final_response": "{\"message\": \"Namaste dost! Main aapko Hindi sikhane mein madad kar sakta hun. Aap ready hain?\", \"translation\": \"Hello friend! I can help you learn Hindi. Are you ready?\"}",
  "current_step": "response_completed"
}
```
*Note: User said "brother" but agent responded with "dost" (friend) - gender neutral*

### Example 3: Valid Spanish Input (Gender Neutral Response)
**Request:**
```json
{
  "user_input": "Doctor, I have a headache, sister",
  "role": "doctor", 
  "language": "spanish"
}
```

**Response:**
```json
{
  "final_response": "{\"message\": \"Buenos días amigo! Comprendo que tiene dolor de cabeza. ¿Desde cuándo siente este dolor?\", \"translation\": \"Good morning friend! I understand you have a headache. Since when have you been feeling this pain?\"}",
  "current_step": "response_completed"
}
```
*Note: User said "sister" but agent responded with "amigo" (friend) - gender neutral*

### Example 4: Invalid Native Script (Arabic script when expecting Arabic in English)
**Request:**
```json
{
  "user_input": "مرحبا، كيف حالك؟",
  "role": "friend",
  "language": "arabic"
}
```

**Response:**
```json
{
  "final_response": "Aasif, madha qult?",
  "current_step": "language_error_completed"
}
```

## How It Works

### Enhanced Agent Graph Flow
1. **Input Processing**: User provides message, role, and target language
2. **Language Validation**: Orchestrator validates input language format
   - ✅ **Valid**: English text or target language in English characters → Continue to step 3
   - ❌ **Invalid**: Different language or native script → Route to Error Agent → END
3. **Orchestrator Analysis**: Analyzes the request considering role and language context
4. **Response Agent**: Generates character-appropriate response in target language
5. **Output**: Returns transliterated response maintaining role authenticity

### Language Validation Rules
- ✅ **ACCEPT**: Plain English text
- ✅ **ACCEPT**: Target language written in English/Latin characters
- ❌ **REJECT**: Native scripts (Arabic, Devanagari, Chinese, etc.)
- ❌ **REJECT**: Different languages than specified target language or English

### Error Handling Flow
When language validation fails:
1. Route to `language_error_agent`
2. Generate "Sorry, what did you say?" in target language (English characters)
3. End conversation (no further processing)

### Key Components

#### 1. Enhanced AgentState
Enhanced TypedDict that includes:
- `role`: The character/persona to embody
- `language`: Target language for responses
- `language_valid`: Boolean indicating if input passed validation
- Standard fields (messages, user_input, etc.)

#### 2. Enhanced Orchestrator Agent
- **NEW**: Validates user input language format first
- Analyzes requests with role-playing context
- Provides character-specific guidance
- Considers cultural appropriateness for the target language

#### 3. Enhanced Response Agent
- Maintains character consistency
- Responds in target language using English characters
- Follows cultural and linguistic patterns appropriate to the language

#### 4. Language Error Agent
- **NEW**: Handles language validation failures
- Generates polite error messages in target language
- Uses English transliteration for error responses
- Ends conversation after error message

## Supported Languages

The system can handle any language that can be transliterated into English characters:

- **Hindi**: "Namaste! Kaise hain aap?"
- **Spanish**: "¡Hola! ¿Cómo está usted?"
- **Arabic**: "Marhaba! Kayf halak?"
- **French**: "Bonjour! Comment allez-vous?"
- **German**: "Guten Tag! Wie geht es Ihnen?"
- **Italian**: "Buongiorno! Come sta?"
- **Portuguese**: "Olá! Como está?"
- **Russian**: "Privet! Kak dela?"
- **Japanese**: "Konnichiwa! Genki desu ka?"
- **Korean**: "Annyeonghaseyo! Eotteoseyo?"

## Supported Roles

The system can embody various roles with appropriate characteristics:

- **Teacher**: Educational, patient, encouraging
- **Doctor**: Professional, caring, medical expertise
- **Friend**: Casual, supportive, informal
- **Parent**: Nurturing, protective, guidance-oriented
- **Chef**: Passionate about food, creative, helpful with cooking
- **Guide**: Knowledgeable, helpful, informative
- **Coach**: Motivational, goal-oriented, supportive
- **Counselor**: Empathetic, understanding, good listener

## Testing

Run the test suites to verify functionality:

### Basic Role-Playing Tests
```bash
python test_role_playing.py
```

### Language Validation Tests
```bash
python test_language_validation.py
```

The language validation test suite includes:
- ✅ **Valid inputs**: English text and target language in English characters
- ❌ **Invalid inputs**: Different languages, native scripts, wrong language formats
- 🔄 **Error message testing**: Verifies error messages are in correct target language
- 🎭 **Role consistency**: Ensures characters respond appropriately when validation passes

This will test:
- Language validation accuracy
- Error message generation in multiple languages
- Character consistency with valid inputs
- Proper routing between normal flow and error handling

## Implementation Details

### Code Structure
- `agent.py`: Core agent logic with role-playing support
- `models.py`: Request/response models for role-playing
- `router.py`: FastAPI endpoints for role-playing functionality
- `service.py`: Service layer for role-playing processing

### Key Methods
- `process_role_playing()`: Main method for role-playing conversations
- `process_role_playing_message()`: Agent wrapper for role-playing
- Enhanced orchestrator and response agents with role/language awareness

## Future Enhancements

1. **Conversation Memory**: Remember previous interactions within a session
2. **Custom Roles**: Allow users to define custom roles with specific characteristics
3. **Regional Dialects**: Support for regional variations within languages
4. **Voice Characteristics**: Add personality traits and speaking styles
5. **Cultural Context**: Enhanced cultural awareness and appropriate responses