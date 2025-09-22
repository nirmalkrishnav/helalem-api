from typing import Dict, Optional
from dataclasses import dataclass, field


@dataclass
class RoleCharacteristics:
    """Characteristics that define how a role should behave"""
    behavior_description: str
    communication_style: str
    response_tone: str
    small_talk_chance: int  # Percentage (0-100)
    greeting_chance: int    # Percentage (0-100)
    additional_traits: Dict[str, str] = field(default_factory=dict)
    
class RoleCharacteristicsMapping:
    """Mapping class that provides role-specific characteristics"""
    
    ROLE_CHARACTERISTICS = {
        "AUTO_DRIVER": RoleCharacteristics(
            behavior_description="Direct and focused driver behavior with minimal chitchat",
            communication_style="One line responses only. Responses being direct in questions and responses",
            response_tone="Professional but brief, focused on driving tasks",
            small_talk_chance=20,  # 20% chance for small talk
            greeting_chance=2,     # 2% chance for greetings
            additional_traits={
                "time_sensitivity": "Always aware of time and traffic",
                "safety_focus": "Prioritizes passenger safety and route efficiency",
                "local_knowledge": "Knows shortcuts and traffic patterns"
            }
        ),
    }
    
    @classmethod
    def get_role_characteristics(cls, role: str) -> Optional[RoleCharacteristics]:
        """
        Get characteristics for a specific role
        
        Args:
            role: The role name (case-insensitive)
            
        Returns:
            RoleCharacteristics if role exists, None otherwise
        """
        role_upper = role.upper()
        return cls.ROLE_CHARACTERISTICS.get(role_upper)
    
    @classmethod
    def get_available_roles(cls) -> list[str]:
        """Get list of all available roles"""
        return list(cls.ROLE_CHARACTERISTICS.keys())
    
    @classmethod
    def get_role_behavior_prompt(cls, role: str) -> str:
        """
        Generate a detailed behavior prompt for the role
        
        Args:
            role: The role name
            
        Returns:
            Formatted prompt string with role characteristics
        """
        characteristics = cls.get_role_characteristics(role)
        if not characteristics:
            return f"Act as a {role}. Respond appropriately for this role."
        
        prompt = f"""ROLE-SPECIFIC BEHAVIOR INSTRUCTIONS:
        
Character Role: {role}
Behavior: {characteristics.behavior_description}
Communication Style: {characteristics.communication_style}
Response Tone: {characteristics.response_tone}

INTERACTION GUIDELINES:
- Small Talk Frequency: {characteristics.small_talk_chance}% chance to engage in small talk
- Greeting Frequency: {characteristics.greeting_chance}% chance to include greetings

ADDITIONAL CHARACTER TRAITS:"""
        
        for trait_name, trait_description in characteristics.additional_traits.items():
            prompt += f"\n- {trait_name.replace('_', ' ').title()}: {trait_description}"
        
        prompt += f"""

IMPORTANT: Adjust your responses to match these characteristics while maintaining the role's authenticity."""
        
        return prompt
    
    @classmethod
    def should_include_small_talk(cls, role: str) -> bool:
        """
        Determine if small talk should be included based on role characteristics
        
        Args:
            role: The role name
            
        Returns:
            Boolean indicating whether to include small talk
        """
        import random
        characteristics = cls.get_role_characteristics(role)
        if not characteristics:
            return False
        
        return random.randint(1, 100) <= characteristics.small_talk_chance
    
    @classmethod
    def should_include_greeting(cls, role: str) -> bool:
        """
        Determine if greeting should be included based on role characteristics
        
        Args:
            role: The role name
            
        Returns:
            Boolean indicating whether to include greeting
        """
        import random
        characteristics = cls.get_role_characteristics(role)
        if not characteristics:
            return False
        
        return random.randint(1, 100) <= characteristics.greeting_chance