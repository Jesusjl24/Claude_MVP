"""
Data models for the Tech Stack Advisor application.

These Pydantic models define the structure of data flowing through our app.
They provide:
- Type validation (catches bugs early)
- Auto-generated API documentation
- Clear contracts between frontend/backend
"""

from typing import List, Optional
from pydantic import BaseModel, Field


# ============================================================================
# USER INPUT MODELS
# ============================================================================

class SkillAssessment(BaseModel):
    """
    User's skill level assessment.

    We use this to tailor recommendations and learning resources.
    """
    programming_experience: str = Field(
        ...,  # ... means required field
        description="beginner, intermediate, or advanced"
    )
    web_dev_experience: str = Field(
        ...,
        description="none, some, or experienced"
    )
    budget_comfort: str = Field(
        ...,
        description="free-only, low-budget (<$50/mo), or flexible"
    )
    time_to_build: str = Field(
        ...,
        description="1-week, 1-month, or 3-months"
    )
    learning_preference: str = Field(
        ...,
        description="video-tutorials, documentation, or hands-on"
    )


class ProductIdea(BaseModel):
    """
    The user's product idea description.

    This is the raw input the user provides about what they want to build.
    """
    description: str = Field(
        ...,
        min_length=10,
        description="Detailed description of what the user wants to build"
    )
    target_platform: Optional[str] = Field(
        "web",
        description="web, mobile, or both"
    )


class UserRequest(BaseModel):
    """
    Complete user request combining skill assessment and product idea.

    This is what the frontend sends to our backend API.
    """
    skill_assessment: SkillAssessment
    product_idea: ProductIdea


# ============================================================================
# TECH STACK DATA MODELS
# ============================================================================

class TechTool(BaseModel):
    """
    Represents a single tool in our tech stack database.

    This matches the structure of our Google Sheets data.
    """
    name: str
    category: str
    pricing_free: str
    pricing_starter: str
    pricing_pro: str
    use_cases: str
    learning_curve: str
    integration_capabilities: str
    best_for: str


# ============================================================================
# AGENT OUTPUT MODELS
# ============================================================================

class DirectoryAgentOutput(BaseModel):
    """
    Output from the Directory Agent.

    Contains tools retrieved from the database that match the user's needs.
    """
    relevant_tools: List[TechTool]
    reasoning: str = Field(
        ...,
        description="Why these tools were selected"
    )


class ArchitectAgentOutput(BaseModel):
    """
    Output from the Architect Agent.

    Strategic recommendation for implementing the MVP.
    """
    recommended_stack: List[str] = Field(
        ...,
        description="List of recommended tool names"
    )
    justification: str = Field(
        ...,
        description="Why this stack is best for their idea"
    )
    implementation_steps: List[str] = Field(
        ...,
        description="Step-by-step roadmap to build the MVP"
    )
    estimated_timeline: str = Field(
        ...,
        description="Realistic time estimate (e.g., '2-3 weeks')"
    )


class LearningResource(BaseModel):
    """
    A single learning resource (YouTube video, tutorial, etc.)
    """
    title: str
    url: str
    platform: str = "YouTube"
    duration: Optional[str] = None
    difficulty: str = Field(
        ...,
        description="beginner, intermediate, or advanced"
    )


class LearningAgentOutput(BaseModel):
    """
    Output from the Learning Agent.

    Curated tutorials tailored to the user's skill level and chosen stack.
    """
    resources: List[LearningResource]
    learning_path: str = Field(
        ...,
        description="Suggested order and approach for learning"
    )


class CostBreakdown(BaseModel):
    """
    Cost breakdown for a single tool.
    """
    tool_name: str
    monthly_cost: float
    tier: str = Field(
        ...,
        description="free, starter, or pro"
    )
    reasoning: str = Field(
        ...,
        description="Why this tier was recommended"
    )


class CostAgentOutput(BaseModel):
    """
    Output from the Cost Agent.

    Complete cost analysis for the recommended stack.
    """
    tool_costs: List[CostBreakdown]
    total_monthly_cost: float
    total_annual_cost: float
    cost_optimization_tips: List[str] = Field(
        ...,
        description="Ways to reduce costs"
    )


# ============================================================================
# FINAL RECOMMENDATION MODEL
# ============================================================================

class TechStackRecommendation(BaseModel):
    """
    The complete recommendation sent back to the user.

    This combines outputs from all 4 agents into a cohesive response.
    """
    # From Architect Agent
    recommended_stack: List[str]
    justification: str
    implementation_steps: List[str]
    estimated_timeline: str

    # From Learning Agent
    learning_resources: List[LearningResource]
    learning_path: str

    # From Cost Agent
    cost_breakdown: List[CostBreakdown]
    total_monthly_cost: float
    total_annual_cost: float
    cost_optimization_tips: List[str]

    # Additional metadata
    tools_details: List[TechTool] = Field(
        ...,
        description="Full details of recommended tools"
    )


# ============================================================================
# API RESPONSE MODELS
# ============================================================================

class APIResponse(BaseModel):
    """
    Standard API response wrapper.

    Provides consistent response format for all endpoints.
    """
    success: bool
    message: str
    data: Optional[TechStackRecommendation] = None
    error: Optional[str] = None
