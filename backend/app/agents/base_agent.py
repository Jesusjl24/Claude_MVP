"""
Base Agent Class

This is the foundation for all our AI agents.
It handles communication with Claude API and provides common utilities.

Why inheritance?
- Write API calling logic once, use it everywhere
- Easy to swap AI models (just change this file)
- Consistent error handling across all agents
"""

import os
from typing import Optional, Dict, Any
from anthropic import Anthropic


class BaseAgent:
    """
    Base class for all AI agents.

    All our agents (Directory, Architect, Learning, Cost) inherit from this.

    Attributes:
        name: The agent's name (e.g., "Directory Agent")
        system_prompt: Instructions that define the agent's role
        client: Anthropic API client
        model: Which Claude model to use
    """

    def __init__(
        self,
        name: str,
        system_prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ):
        """
        Initialize the agent.

        Args:
            name: Agent's name for logging
            system_prompt: The instructions that define this agent's behavior
            model: Claude model to use (defaults to env variable)
            temperature: Creativity level (0=deterministic, 1=creative)
            max_tokens: Maximum response length
        """
        self.name = name
        self.system_prompt = system_prompt

        # Configuration from environment or defaults
        self.model = model or os.getenv('DEFAULT_MODEL', 'claude-3-5-sonnet-20241022')
        self.temperature = temperature
        self.max_tokens = max_tokens

        # Initialize Anthropic client
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError(
                "❌ ANTHROPIC_API_KEY not found in environment variables. "
                "Please set it in your .env file."
            )

        self.client = Anthropic(api_key=api_key)

        print(f"✅ {self.name} initialized with model: {self.model}")

    def _call_claude(self, user_message: str) -> str:
        """
        Make an API call to Claude.

        This is the core method that all agents use to get AI responses.

        Args:
            user_message: The message/question to send to Claude

        Returns:
            Claude's response as a string

        How it works:
        1. System prompt defines the agent's role (e.g., "You are an architect agent...")
        2. User message is the specific task (e.g., "Recommend a stack for...")
        3. Claude responds based on both
        """
        try:
            print(f"🤖 {self.name} is thinking...")

            # Call Claude API
            message = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=self.system_prompt,  # Agent's role/instructions
                messages=[
                    {
                        "role": "user",
                        "content": user_message
                    }
                ]
            )

            # Extract the text response
            response_text = message.content[0].text

            print(f"✅ {self.name} completed its task")
            return response_text

        except Exception as e:
            error_msg = f"❌ Error in {self.name}: {str(e)}"
            print(error_msg)
            raise Exception(error_msg)

    def _call_claude_with_json(
        self,
        user_message: str,
        response_format: Optional[str] = None
    ) -> str:
        """
        Call Claude and expect a JSON response.

        Some agents need to return structured data (JSON) instead of plain text.
        We ask Claude to format its response as JSON.

        Args:
            user_message: The message to send
            response_format: Description of expected JSON structure

        Returns:
            Claude's response (should be valid JSON)

        Example:
            response = agent._call_claude_with_json(
                "Find tools for mobile apps",
                response_format="{ tools: [...], reasoning: '...' }"
            )
        """
        # Add JSON formatting instruction to the message
        json_instruction = "\n\nIMPORTANT: Respond with valid JSON only. No markdown, no explanations."

        if response_format:
            json_instruction += f"\n\nExpected format:\n{response_format}"

        enhanced_message = user_message + json_instruction

        return self._call_claude(enhanced_message)

    def execute(self, *args, **kwargs) -> Any:
        """
        Execute the agent's main task.

        This is overridden by each specific agent (Directory, Architect, etc.)
        Each agent implements its own logic here.

        Raises:
            NotImplementedError: If not overridden by subclass
        """
        raise NotImplementedError(
            f"{self.name} must implement the execute() method"
        )

    def __str__(self) -> str:
        """String representation of the agent."""
        return f"{self.name} (model: {self.model})"

    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return (
            f"<BaseAgent name='{self.name}' "
            f"model='{self.model}' "
            f"temp={self.temperature}>"
        )


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def format_tools_for_prompt(tools: list) -> str:
    """
    Format a list of TechTool objects into a readable string for Claude.

    This makes it easy for agents to include tool data in their prompts.

    Args:
        tools: List of TechTool objects

    Returns:
        Formatted string with tool information

    Example output:
        '''
        1. Bubble (No-Code Platform)
           - Use cases: Web apps, SaaS, Marketplaces
           - Learning curve: Medium-High
           - Pricing: Free, $29/mo starter, $129/mo pro
           ...
        '''
    """
    if not tools:
        return "No tools provided."

    formatted = []
    for i, tool in enumerate(tools, 1):
        tool_info = f"""
{i}. {tool.name} ({tool.category})
   - Use cases: {tool.use_cases}
   - Learning curve: {tool.learning_curve}
   - Best for: {tool.best_for}
   - Pricing: {tool.pricing_free} (free), {tool.pricing_starter} (starter), {tool.pricing_pro} (pro)
   - Integration: {tool.integration_capabilities}
"""
        formatted.append(tool_info.strip())

    return "\n\n".join(formatted)


def extract_json_from_response(response: str) -> str:
    """
    Extract JSON from Claude's response.

    Sometimes Claude adds markdown formatting like ```json ... ```
    This function strips that away to get pure JSON.

    Args:
        response: Claude's response that should contain JSON

    Returns:
        Clean JSON string
    """
    # Remove markdown code blocks if present
    if "```json" in response:
        response = response.split("```json")[1]
        response = response.split("```")[0]
    elif "```" in response:
        response = response.split("```")[1]
        response = response.split("```")[0]

    return response.strip()
