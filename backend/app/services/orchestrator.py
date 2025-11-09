"""
Agent Orchestrator

This is the conductor that coordinates all 4 AI agents.

It manages the workflow:
1. Directory Agent → Find relevant tools
2. Architect Agent → Create implementation strategy
3. Learning Agent → Curate educational resources
4. Cost Agent → Calculate total costs
5. Combine all outputs into final recommendation
"""

from typing import Dict, Any
from app.models.schemas import (
    UserRequest,
    TechStackRecommendation,
    ProductIdea,
    SkillAssessment
)
from app.agents.directory_agent import DirectoryAgent
from app.agents.architect_agent import ArchitectAgent
from app.agents.learning_agent import LearningAgent
from app.agents.cost_agent import CostAgent


class AgentOrchestrator:
    """
    Orchestrates the multi-agent workflow.

    This class manages the sequential execution of all agents
    and combines their outputs into a cohesive recommendation.
    """

    def __init__(self):
        """Initialize all agents."""
        print("\n" + "="*60)
        print("🚀 Initializing AI Agent Orchestrator")
        print("="*60)

        try:
            # Initialize all 4 agents
            self.directory_agent = DirectoryAgent()
            self.architect_agent = ArchitectAgent()
            self.learning_agent = LearningAgent()
            self.cost_agent = CostAgent()

            print("✅ All agents initialized successfully")

        except Exception as e:
            print(f"❌ Error initializing agents: {e}")
            raise

    def process_request(self, user_request: UserRequest) -> TechStackRecommendation:
        """
        Process a user request through all agents.

        This is the main orchestration method that coordinates everything.

        Args:
            user_request: Complete user request with idea and skill assessment

        Returns:
            TechStackRecommendation with combined outputs from all agents

        Flow:
        1. Directory Agent finds relevant tools
        2. Architect Agent creates strategy from those tools
        3. Learning Agent curates resources for the strategy
        4. Cost Agent calculates costs
        5. Combine everything into final recommendation
        """

        print("\n" + "="*60)
        print("🎯 PROCESSING USER REQUEST")
        print("="*60)
        print(f"Product Idea: {user_request.product_idea.description[:100]}...")
        print(f"Skill Level: {user_request.skill_assessment.programming_experience}")
        print("="*60)

        try:
            # ================================================================
            # STEP 1: DIRECTORY AGENT - Find Relevant Tools
            # ================================================================
            print("\n[1/4] Running Directory Agent...")

            directory_output = self.directory_agent.execute(
                product_idea=user_request.product_idea,
                skill_assessment=user_request.skill_assessment
            )

            print(f"✅ Found {len(directory_output.relevant_tools)} relevant tools")

            # ================================================================
            # STEP 2: ARCHITECT AGENT - Create Implementation Strategy
            # ================================================================
            print("\n[2/4] Running Architect Agent...")

            architect_output = self.architect_agent.execute(
                product_idea=user_request.product_idea,
                skill_assessment=user_request.skill_assessment,
                curated_tools=directory_output.relevant_tools
            )

            print(f"✅ Strategy created with {len(architect_output.recommended_stack)} tools")

            # ================================================================
            # STEP 3: LEARNING AGENT - Curate Educational Resources
            # ================================================================
            print("\n[3/4] Running Learning Agent...")

            learning_output = self.learning_agent.execute(
                recommended_stack=architect_output.recommended_stack,
                skill_assessment=user_request.skill_assessment
            )

            print(f"✅ Curated {len(learning_output.resources)} learning resources")

            # ================================================================
            # STEP 4: COST AGENT - Calculate Costs
            # ================================================================
            print("\n[4/4] Running Cost Agent...")

            cost_output = self.cost_agent.execute(
                recommended_stack=architect_output.recommended_stack,
                all_tools=directory_output.relevant_tools,
                skill_assessment=user_request.skill_assessment
            )

            print(f"✅ Total monthly cost: ${cost_output.total_monthly_cost}")

            # ================================================================
            # STEP 5: COMBINE ALL OUTPUTS
            # ================================================================
            print("\n✨ Combining all agent outputs into final recommendation...")

            # Get full details for recommended tools
            tools_details = [
                tool for tool in directory_output.relevant_tools
                if tool.name in architect_output.recommended_stack
            ]

            # Create final recommendation
            recommendation = TechStackRecommendation(
                # From Architect Agent
                recommended_stack=architect_output.recommended_stack,
                justification=architect_output.justification,
                implementation_steps=architect_output.implementation_steps,
                estimated_timeline=architect_output.estimated_timeline,

                # From Learning Agent
                learning_resources=learning_output.resources,
                learning_path=learning_output.learning_path,

                # From Cost Agent
                cost_breakdown=cost_output.tool_costs,
                total_monthly_cost=cost_output.total_monthly_cost,
                total_annual_cost=cost_output.total_annual_cost,
                cost_optimization_tips=cost_output.cost_optimization_tips,

                # Additional data
                tools_details=tools_details
            )

            print("\n" + "="*60)
            print("✅ RECOMMENDATION COMPLETE")
            print("="*60)
            print(f"Stack: {', '.join(recommendation.recommended_stack)}")
            print(f"Monthly Cost: ${recommendation.total_monthly_cost}")
            print(f"Timeline: {recommendation.estimated_timeline}")
            print(f"Resources: {len(recommendation.learning_resources)} tutorials")
            print("="*60 + "\n")

            return recommendation

        except Exception as e:
            print(f"\n❌ Error in orchestration: {e}")
            raise Exception(f"Failed to generate recommendation: {str(e)}")

    def get_agent_status(self) -> Dict[str, str]:
        """
        Get status of all agents.

        Useful for debugging and health checks.

        Returns:
            Dictionary with agent names and their status
        """
        return {
            "directory_agent": str(self.directory_agent),
            "architect_agent": str(self.architect_agent),
            "learning_agent": str(self.learning_agent),
            "cost_agent": str(self.cost_agent)
        }


# ============================================================================
# SINGLETON INSTANCE
# ============================================================================

_orchestrator_instance = None


def get_orchestrator() -> AgentOrchestrator:
    """
    Get the singleton orchestrator instance.

    Why singleton? Agents are expensive to initialize (load models, connect to APIs).
    We only want to do this once when the server starts.

    Returns:
        AgentOrchestrator instance
    """
    global _orchestrator_instance

    if _orchestrator_instance is None:
        _orchestrator_instance = AgentOrchestrator()

    return _orchestrator_instance
