"""
Directory Agent

This agent's job: Find relevant tools from our tech stack database.

Think of it as a librarian who knows every tool and can quickly find
the ones most relevant to what you want to build.
"""

import json
from typing import List
from app.agents.base_agent import BaseAgent, format_tools_for_prompt, extract_json_from_response
from app.models.schemas import TechTool, DirectoryAgentOutput, SkillAssessment, ProductIdea
from app.services.sheets_service import get_sheets_service


class DirectoryAgent(BaseAgent):
    """
    The Directory Agent retrieves relevant tools from the database.

    Process:
    1. Receives user's product idea and skill level
    2. Queries all tools from Google Sheets
    3. Uses AI to filter the most relevant ones
    4. Returns curated list with reasoning
    """

    def __init__(self):
        """Initialize Directory Agent with its specific role."""

        system_prompt = """You are an expert Directory Agent for a tech stack recommendation system.

Your job is to analyze a user's product idea and skill level, then identify the most relevant tools from a provided database.

GUIDELINES:
- Focus on tools that match the product requirements
- Consider the user's skill level (beginners need easier tools)
- Prioritize tools that work well together
- Select 5-10 most relevant tools (not all of them)
- Think about the full stack: frontend, backend, database, auth, payments if needed
- Consider the learning curve and time constraints

IMPORTANT: You will receive a complete list of available tools. Your job is to SELECT and FILTER the most appropriate ones, not to invent new tools.

Return your analysis as JSON with this structure:
{
    "selected_tool_names": ["Tool1", "Tool2", ...],
    "reasoning": "Explanation of why these tools were selected and how they work together"
}
"""

        super().__init__(
            name="Directory Agent",
            system_prompt=system_prompt,
            temperature=0.3  # Lower temperature for more consistent filtering
        )

    def execute(
        self,
        product_idea: ProductIdea,
        skill_assessment: SkillAssessment
    ) -> DirectoryAgentOutput:
        """
        Find relevant tools for the user's product idea.

        Args:
            product_idea: What the user wants to build
            skill_assessment: User's skill level and preferences

        Returns:
            DirectoryAgentOutput with curated tools and reasoning

        How it works:
        1. Fetch all tools from Google Sheets
        2. Format them for Claude
        3. Ask Claude to select the most relevant ones
        4. Return the filtered list
        """

        print(f"\n{'='*60}")
        print(f"🔍 {self.name} is analyzing the tech stack database...")
        print(f"{'='*60}")

        # Step 1: Get all tools from database
        sheets_service = get_sheets_service()
        all_tools = sheets_service.get_all_tools()

        if not all_tools:
            raise Exception("No tools found in database. Please check Google Sheets connection.")

        print(f"📊 Found {len(all_tools)} tools in database")

        # Step 2: Format tools for Claude
        tools_formatted = format_tools_for_prompt(all_tools)

        # Step 3: Create the analysis prompt
        user_message = f"""
PRODUCT IDEA:
{product_idea.description}
Target Platform: {product_idea.target_platform}

USER SKILL LEVEL:
- Programming Experience: {skill_assessment.programming_experience}
- Web Dev Experience: {skill_assessment.web_dev_experience}
- Budget: {skill_assessment.budget_comfort}
- Timeline: {skill_assessment.time_to_build}
- Learning Preference: {skill_assessment.learning_preference}

AVAILABLE TOOLS IN DATABASE:
{tools_formatted}

Task: Select 5-10 most relevant tools from the above list that would help this user build their MVP.
Consider their skill level, budget, and timeline. Focus on tools that work well together.

Return ONLY valid JSON with selected_tool_names and reasoning.
"""

        # Step 4: Get Claude's analysis
        response = self._call_claude_with_json(user_message)

        # Step 5: Parse the JSON response
        try:
            clean_json = extract_json_from_response(response)
            parsed_response = json.loads(clean_json)

            selected_names = parsed_response.get('selected_tool_names', [])
            reasoning = parsed_response.get('reasoning', '')

            # Step 6: Get full tool objects for selected tools
            relevant_tools = [
                tool for tool in all_tools
                if tool.name in selected_names
            ]

            print(f"✅ Selected {len(relevant_tools)} relevant tools")

            return DirectoryAgentOutput(
                relevant_tools=relevant_tools,
                reasoning=reasoning
            )

        except json.JSONDecodeError as e:
            print(f"⚠️  Failed to parse JSON response: {e}")
            print(f"Raw response: {response[:200]}...")

            # Fallback: Return a reasonable default based on common patterns
            return self._fallback_selection(all_tools, product_idea, skill_assessment)

    def _fallback_selection(
        self,
        all_tools: List[TechTool],
        product_idea: ProductIdea,
        skill_assessment: SkillAssessment
    ) -> DirectoryAgentOutput:
        """
        Fallback method if AI response parsing fails.

        Uses simple keyword matching and skill level filtering.
        This ensures the app still works even if AI returns unexpected format.
        """
        print("🔄 Using fallback tool selection...")

        selected_tools = []

        # For beginners, prioritize no-code and easy AI tools
        if skill_assessment.programming_experience == "beginner":
            categories = ["No-Code Platform", "Vibe Coding AI", "Automation"]
            selected_tools = [
                tool for tool in all_tools
                if tool.category in categories and tool.learning_curve in ["Easy", "Medium"]
            ][:8]

        # For intermediate users, mix of no-code and traditional tools
        elif skill_assessment.programming_experience == "intermediate":
            selected_tools = [
                tool for tool in all_tools
                if tool.learning_curve != "Hard"
            ][:8]

        # For advanced users, prioritize flexibility
        else:
            selected_tools = all_tools[:8]

        return DirectoryAgentOutput(
            relevant_tools=selected_tools,
            reasoning="Selected tools based on skill level and common MVP patterns (fallback mode)."
        )
