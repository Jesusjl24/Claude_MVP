"""
Architect Agent

This agent's job: Create a strategic implementation plan.

Think of it as a technical architect who:
- Chooses the best tools from the curated list
- Designs how they fit together
- Creates a step-by-step roadmap
- Estimates realistic timeline
"""

import json
from typing import List
from app.agents.base_agent import BaseAgent, format_tools_for_prompt, extract_json_from_response
from app.models.schemas import (
    TechTool,
    ArchitectAgentOutput,
    ProductIdea,
    SkillAssessment
)


class ArchitectAgent(BaseAgent):
    """
    The Architect Agent creates the implementation strategy.

    It receives:
    - User's product idea
    - User's skill level
    - Curated list of tools (from Directory Agent)

    It returns:
    - Final recommended tech stack (3-6 tools typically)
    - Justification for choices
    - Step-by-step implementation plan
    - Timeline estimate
    """

    def __init__(self):
        """Initialize Architect Agent with its specific role."""

        system_prompt = """You are an expert Software Architect Agent specializing in MVP development.

Your job is to analyze a product idea and recommend the optimal tech stack from a curated list of tools.

GUIDELINES:
1. **Keep it simple**: MVPs should be built quickly. Prefer fewer tools that integrate well.
2. **Match skill level**: Beginners need easier tools. Don't recommend complex setups.
3. **Think full-stack**: Consider all layers needed:
   - Frontend/UI (how users interact)
   - Backend/Logic (if needed - many no-code tools include this)
   - Database (where to store data)
   - Auth (if users need accounts)
   - Payments (if monetization is needed)
   - Automation (if workflows need to be automated)

4. **Integrations matter**: Recommend tools that work well together.
5. **Timeline realism**: Be honest about how long it takes to learn and build.

RECOMMENDATION STRATEGY:
- For very simple ideas (landing pages, portfolios): 1-2 tools max
- For standard apps (CRUD, dashboards): 3-5 tools
- For complex apps (marketplaces, social networks): 5-6 tools

IMPORTANT: Base your recommendations ONLY on the provided tools. Don't invent new ones.

Return your analysis as JSON:
{
    "recommended_stack": ["Tool1", "Tool2", ...],
    "justification": "Clear explanation of why these tools work together for this specific idea",
    "implementation_steps": ["Step 1: ...", "Step 2: ...", ...],
    "estimated_timeline": "realistic estimate like '2-3 weeks' or '1 month'"
}
"""

        super().__init__(
            name="Architect Agent",
            system_prompt=system_prompt,
            temperature=0.5  # Balanced creativity and consistency
        )

    def execute(
        self,
        product_idea: ProductIdea,
        skill_assessment: SkillAssessment,
        curated_tools: List[TechTool]
    ) -> ArchitectAgentOutput:
        """
        Create implementation strategy for the MVP.

        Args:
            product_idea: What the user wants to build
            skill_assessment: User's skill level and constraints
            curated_tools: Tools filtered by Directory Agent

        Returns:
            ArchitectAgentOutput with recommended stack and implementation plan

        How it works:
        1. Receives curated tools (already filtered for relevance)
        2. Analyzes which combination is best
        3. Creates implementation roadmap
        4. Estimates timeline
        """

        print(f"\n{'='*60}")
        print(f"🏗️  {self.name} is designing your implementation strategy...")
        print(f"{'='*60}")

        # Format the curated tools
        tools_formatted = format_tools_for_prompt(curated_tools)

        # Create the strategy prompt
        user_message = f"""
PRODUCT IDEA:
{product_idea.description}
Target Platform: {product_idea.target_platform}

USER CONTEXT:
- Programming Experience: {skill_assessment.programming_experience}
- Web Dev Experience: {skill_assessment.web_dev_experience}
- Budget: {skill_assessment.budget_comfort}
- Timeline: {skill_assessment.time_to_build}
- Learning Preference: {skill_assessment.learning_preference}

CURATED TOOLS TO CHOOSE FROM:
{tools_formatted}

Task:
1. Select the BEST 3-6 tools from the above list for building this MVP
2. Explain WHY this combination is ideal (integration, learning curve, capabilities)
3. Create a step-by-step implementation plan
4. Provide a realistic timeline considering the user's skill level

Be specific and practical. Think about what the user needs to build, not what's theoretically possible.

Return ONLY valid JSON with recommended_stack, justification, implementation_steps, and estimated_timeline.
"""

        # Get Claude's architectural analysis
        response = self._call_claude_with_json(user_message)

        # Parse the JSON response
        try:
            clean_json = extract_json_from_response(response)
            parsed_response = json.loads(clean_json)

            recommended_stack = parsed_response.get('recommended_stack', [])
            justification = parsed_response.get('justification', '')
            implementation_steps = parsed_response.get('implementation_steps', [])
            estimated_timeline = parsed_response.get('estimated_timeline', 'Varies')

            print(f"✅ Recommended stack: {', '.join(recommended_stack)}")
            print(f"📅 Estimated timeline: {estimated_timeline}")

            return ArchitectAgentOutput(
                recommended_stack=recommended_stack,
                justification=justification,
                implementation_steps=implementation_steps,
                estimated_timeline=estimated_timeline
            )

        except json.JSONDecodeError as e:
            print(f"⚠️  Failed to parse JSON response: {e}")
            print(f"Raw response: {response[:200]}...")

            # Fallback: Return a basic recommendation
            return self._fallback_recommendation(curated_tools, skill_assessment)

    def _fallback_recommendation(
        self,
        curated_tools: List[TechTool],
        skill_assessment: SkillAssessment
    ) -> ArchitectAgentOutput:
        """
        Fallback method if AI response parsing fails.

        Provides a reasonable default recommendation.
        """
        print("🔄 Using fallback architecture strategy...")

        # Take top 4 tools from curated list
        recommended_tools = [tool.name for tool in curated_tools[:4]]

        # Adjust timeline based on skill level
        timeline_map = {
            "beginner": "3-4 weeks",
            "intermediate": "2-3 weeks",
            "advanced": "1-2 weeks"
        }
        timeline = timeline_map.get(
            skill_assessment.programming_experience,
            "2-3 weeks"
        )

        return ArchitectAgentOutput(
            recommended_stack=recommended_tools,
            justification="Selected top tools based on relevance and ease of use (fallback mode).",
            implementation_steps=[
                "Set up accounts for each recommended tool",
                "Follow official getting-started tutorials",
                "Build core features one at a time",
                "Integrate tools together",
                "Test with real users",
                "Iterate based on feedback"
            ],
            estimated_timeline=timeline
        )
