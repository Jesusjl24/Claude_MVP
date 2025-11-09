"""
Cost Agent

This agent's job: Calculate the total cost of the recommended tech stack.

Think of it as a financial advisor who:
- Analyzes pricing tiers for each tool
- Recommends the right tier based on MVP needs
- Calculates monthly and annual costs
- Suggests ways to save money
"""

import json
import re
from typing import List
from app.agents.base_agent import BaseAgent, extract_json_from_response
from app.models.schemas import (
    TechTool,
    CostBreakdown,
    CostAgentOutput,
    SkillAssessment
)


class CostAgent(BaseAgent):
    """
    The Cost Agent calculates total costs for the recommended stack.

    It receives:
    - Recommended tools (from Architect Agent)
    - Full tool details including pricing (from Directory Agent)
    - User's budget constraints

    It returns:
    - Cost breakdown per tool
    - Total monthly/annual costs
    - Cost optimization tips
    """

    def __init__(self):
        """Initialize Cost Agent with its specific role."""

        system_prompt = """You are an expert Cost Analysis Agent specializing in SaaS pricing and MVP budgeting.

Your job is to analyze the pricing of recommended tools and calculate realistic costs for an MVP.

GUIDELINES:
1. **MVP-first thinking**: Recommend the MINIMUM viable tier, not the most feature-rich
2. **Start free when possible**: If a free tier exists and is sufficient for MVP, use it
3. **Growth-aware**: Note when they might need to upgrade (e.g., "Free until 1000 users")
4. **Realistic estimates**: Consider actual usage, not just list prices
5. **Cost optimization**: Always suggest ways to reduce costs

TIER SELECTION STRATEGY:
- Free tier: Use if it supports MVP requirements (limited users, basic features OK)
- Starter tier: Use if free tier is too limited but Pro is overkill
- Pro tier: Only if specific pro features are absolutely needed for MVP

COST OPTIMIZATION IDEAS:
- Using free tiers initially
- Annual billing discounts (if mentioned)
- Free alternatives for non-critical features
- Combining tools to reduce total count
- Using student/startup discounts (if applicable)

Return your analysis as JSON:
{
    "tool_costs": [
        {
            "tool_name": "ToolName",
            "monthly_cost": 0.00,
            "tier": "free",
            "reasoning": "Why this tier is recommended"
        },
        ...
    ],
    "total_monthly_cost": 0.00,
    "total_annual_cost": 0.00,
    "cost_optimization_tips": ["Tip 1", "Tip 2", ...]
}

IMPORTANT: Parse pricing strings carefully. Format: "$20/month", "Free", "$99/month"
"""

        super().__init__(
            name="Cost Agent",
            system_prompt=system_prompt,
            temperature=0.3  # Low temperature for accurate calculations
        )

    def execute(
        self,
        recommended_stack: List[str],
        all_tools: List[TechTool],
        skill_assessment: SkillAssessment
    ) -> CostAgentOutput:
        """
        Calculate costs for the recommended stack.

        Args:
            recommended_stack: List of recommended tool names
            all_tools: Full list of tools with pricing details
            skill_assessment: User's budget constraints

        Returns:
            CostAgentOutput with detailed cost breakdown

        How it works:
        1. Extract pricing info for recommended tools
        2. Analyze user's budget constraints
        3. Recommend appropriate tier for each tool
        4. Calculate totals
        5. Suggest cost optimizations
        """

        print(f"\n{'='*60}")
        print(f"💰 {self.name} is calculating costs...")
        print(f"{'='*60}")

        # Get full details for recommended tools
        recommended_tools = [
            tool for tool in all_tools
            if tool.name in recommended_stack
        ]

        if not recommended_tools:
            print("⚠️  No tools found for cost calculation")
            return self._fallback_cost_analysis(recommended_stack)

        # Format tool pricing information
        tools_pricing_info = self._format_pricing_info(recommended_tools)

        # Create the cost analysis prompt
        user_message = f"""
RECOMMENDED TOOLS AND THEIR PRICING:
{tools_pricing_info}

USER BUDGET:
{skill_assessment.budget_comfort}

Task:
For each tool, recommend the appropriate pricing tier for an MVP and calculate costs.

Consider:
1. This is an MVP (Minimum Viable Product) - they don't need all features yet
2. User's budget constraint: {skill_assessment.budget_comfort}
3. Start with free tiers when sufficient
4. Only recommend paid tiers if absolutely necessary for core functionality

Provide:
- Cost breakdown for each tool with tier justification
- Total monthly and annual costs
- 3-5 practical cost optimization tips

Return ONLY valid JSON with tool_costs, total_monthly_cost, total_annual_cost, and cost_optimization_tips.
"""

        # Get Claude's cost analysis
        response = self._call_claude_with_json(user_message)

        # Parse the JSON response
        try:
            clean_json = extract_json_from_response(response)
            parsed_response = json.loads(clean_json)

            tool_costs_data = parsed_response.get('tool_costs', [])
            total_monthly = parsed_response.get('total_monthly_cost', 0.0)
            total_annual = parsed_response.get('total_annual_cost', 0.0)
            optimization_tips = parsed_response.get('cost_optimization_tips', [])

            # Convert to CostBreakdown objects
            tool_costs = []
            for cost_data in tool_costs_data:
                try:
                    cost_breakdown = CostBreakdown(
                        tool_name=cost_data.get('tool_name', ''),
                        monthly_cost=float(cost_data.get('monthly_cost', 0.0)),
                        tier=cost_data.get('tier', 'free'),
                        reasoning=cost_data.get('reasoning', '')
                    )
                    tool_costs.append(cost_breakdown)
                except Exception as e:
                    print(f"⚠️  Skipping invalid cost entry: {e}")
                    continue

            print(f"✅ Total monthly cost: ${total_monthly}")
            print(f"✅ Total annual cost: ${total_annual}")

            return CostAgentOutput(
                tool_costs=tool_costs,
                total_monthly_cost=float(total_monthly),
                total_annual_cost=float(total_annual),
                cost_optimization_tips=optimization_tips
            )

        except json.JSONDecodeError as e:
            print(f"⚠️  Failed to parse JSON response: {e}")
            print(f"Raw response: {response[:200]}...")

            # Fallback: Use simple cost calculation
            return self._fallback_cost_analysis(recommended_stack, recommended_tools)

    def _format_pricing_info(self, tools: List[TechTool]) -> str:
        """Format tool pricing information for the prompt."""
        formatted = []

        for tool in tools:
            pricing_info = f"""
{tool.name}:
- Free tier: {tool.pricing_free}
- Starter tier: {tool.pricing_starter}
- Pro tier: {tool.pricing_pro}
- Best for: {tool.best_for}
"""
            formatted.append(pricing_info.strip())

        return "\n\n".join(formatted)

    def _fallback_cost_analysis(
        self,
        recommended_stack: List[str],
        recommended_tools: List[TechTool] = None
    ) -> CostAgentOutput:
        """
        Fallback method if AI response parsing fails.

        Uses simple heuristics to estimate costs.
        """
        print("🔄 Using fallback cost calculation...")

        tool_costs = []
        total_monthly = 0.0

        if recommended_tools:
            # Try to parse pricing from tool data
            for tool in recommended_tools:
                # Try to extract numeric cost from starter tier
                monthly_cost = self._extract_price(tool.pricing_free)

                # If free tier is limited, assume starter tier for MVP
                if "limited" in tool.pricing_free.lower() or monthly_cost == 0:
                    monthly_cost = self._extract_price(tool.pricing_starter)
                    tier = "starter"
                else:
                    tier = "free"

                tool_costs.append(
                    CostBreakdown(
                        tool_name=tool.name,
                        monthly_cost=monthly_cost,
                        tier=tier,
                        reasoning=f"Recommended {tier} tier for MVP"
                    )
                )
                total_monthly += monthly_cost
        else:
            # Very basic fallback - assume $20/month average per tool
            for tool_name in recommended_stack:
                tool_costs.append(
                    CostBreakdown(
                        tool_name=tool_name,
                        monthly_cost=20.0,
                        tier="starter",
                        reasoning="Estimated cost (fallback mode)"
                    )
                )
                total_monthly += 20.0

        return CostAgentOutput(
            tool_costs=tool_costs,
            total_monthly_cost=total_monthly,
            total_annual_cost=total_monthly * 12,
            cost_optimization_tips=[
                "Start with free tiers and upgrade only when needed",
                "Look for student or startup discounts",
                "Consider annual billing for 10-20% savings",
                "Use free alternatives for non-critical features"
            ]
        )

    def _extract_price(self, pricing_string: str) -> float:
        """
        Extract numeric price from pricing string.

        Examples:
        - "$20/month" → 20.0
        - "Free" → 0.0
        - "$99/mo" → 99.0
        """
        if not pricing_string:
            return 0.0

        # Check if it's free
        if "free" in pricing_string.lower():
            return 0.0

        # Try to extract number using regex
        match = re.search(r'\$?(\d+(?:\.\d+)?)', pricing_string)
        if match:
            return float(match.group(1))

        return 0.0
