"""
Learning Agent

This agent's job: Curate educational resources tailored to the user.

Think of it as a personal learning advisor who:
- Knows the recommended tech stack
- Understands your skill level
- Finds the right tutorials in the right order
- Matches your learning style (video, docs, hands-on)
"""

import json
from typing import List
from app.agents.base_agent import BaseAgent, extract_json_from_response
from app.models.schemas import (
    LearningResource,
    LearningAgentOutput,
    SkillAssessment
)


class LearningAgent(BaseAgent):
    """
    The Learning Agent curates educational resources.

    It receives:
    - Recommended tech stack (from Architect Agent)
    - User's skill level and learning preferences

    It returns:
    - 3-5 curated learning resources (tutorials, docs)
    - A suggested learning path (in what order to learn)
    """

    def __init__(self):
        """Initialize Learning Agent with its specific role."""

        system_prompt = """You are an expert Learning Curator Agent specializing in tech education.

Your job is to recommend the best learning resources for someone building an MVP with specific tools.

GUIDELINES:
1. **Match skill level**: Beginners need introductory content. Experts need advanced deep-dives.
2. **Respect learning style**:
   - video-tutorials → YouTube videos
   - documentation → Official docs
   - hands-on → Interactive tutorials, courses with projects

3. **Proper sequencing**: Recommend resources in the order they should be learned
4. **Quality over quantity**: 3-5 high-quality resources > 20 random links
5. **Practical focus**: Prioritize tutorials that build real projects, not just theory
6. **Integration tutorials**: If recommending multiple tools, include resources on how to integrate them

RESOURCE TYPES TO RECOMMEND:
- Official getting-started guides
- YouTube crash courses (20-60 min)
- Full project tutorials (1-3 hours)
- Integration guides (Tool A + Tool B)
- Best practices and common pitfalls

Return your recommendations as JSON:
{
    "resources": [
        {
            "title": "Tutorial title",
            "url": "https://youtube.com/...",
            "platform": "YouTube",
            "duration": "45 min",
            "difficulty": "beginner"
        },
        ...
    ],
    "learning_path": "Step-by-step guide: Start with X, then learn Y, finally integrate Z..."
}

IMPORTANT: Generate realistic tutorial names and URLs based on what actually exists for popular tools.
For the MVP, you can suggest likely tutorial titles - we'll refine with real YouTube API later.
"""

        super().__init__(
            name="Learning Agent",
            system_prompt=system_prompt,
            temperature=0.6  # Slightly creative for variety in resources
        )

    def execute(
        self,
        recommended_stack: List[str],
        skill_assessment: SkillAssessment
    ) -> LearningAgentOutput:
        """
        Curate learning resources for the recommended stack.

        Args:
            recommended_stack: List of tool names (from Architect Agent)
            skill_assessment: User's skill level and preferences

        Returns:
            LearningAgentOutput with curated resources and learning path

        How it works:
        1. Receives the recommended tools
        2. Considers user's skill level and learning style
        3. Generates 3-5 relevant tutorials
        4. Creates a suggested learning sequence
        """

        print(f"\n{'='*60}")
        print(f"📚 {self.name} is curating learning resources...")
        print(f"{'='*60}")

        # Create the curation prompt
        user_message = f"""
RECOMMENDED TECH STACK:
{', '.join(recommended_stack)}

USER PROFILE:
- Programming Experience: {skill_assessment.programming_experience}
- Web Dev Experience: {skill_assessment.web_dev_experience}
- Learning Preference: {skill_assessment.learning_preference}
- Timeline: {skill_assessment.time_to_build}

Task:
Recommend 3-5 high-quality learning resources that will help this user learn the recommended stack.

Consider:
1. Their skill level (don't recommend advanced content to beginners)
2. Their learning style ({skill_assessment.learning_preference})
3. Their timeline ({skill_assessment.time_to_build} - if short, prioritize crash courses)
4. Focus on PRACTICAL tutorials that build real projects

For each resource:
- Suggest realistic tutorial titles (what would actually exist on YouTube/courses)
- Provide plausible URLs (we'll validate/replace with real ones later)
- Specify difficulty level
- Estimate duration

Also provide a learning path that explains the recommended order and why.

Return ONLY valid JSON with resources array and learning_path string.
"""

        # Get Claude's recommendations
        response = self._call_claude_with_json(user_message)

        # Parse the JSON response
        try:
            clean_json = extract_json_from_response(response)
            parsed_response = json.loads(clean_json)

            resources_data = parsed_response.get('resources', [])
            learning_path = parsed_response.get('learning_path', '')

            # Convert to LearningResource objects
            resources = []
            for res_data in resources_data:
                try:
                    resource = LearningResource(
                        title=res_data.get('title', ''),
                        url=res_data.get('url', ''),
                        platform=res_data.get('platform', 'YouTube'),
                        duration=res_data.get('duration'),
                        difficulty=res_data.get('difficulty', 'intermediate')
                    )
                    resources.append(resource)
                except Exception as e:
                    print(f"⚠️  Skipping invalid resource: {e}")
                    continue

            print(f"✅ Curated {len(resources)} learning resources")

            return LearningAgentOutput(
                resources=resources,
                learning_path=learning_path
            )

        except json.JSONDecodeError as e:
            print(f"⚠️  Failed to parse JSON response: {e}")
            print(f"Raw response: {response[:200]}...")

            # Fallback: Return generic resources
            return self._fallback_resources(recommended_stack, skill_assessment)

    def _fallback_resources(
        self,
        recommended_stack: List[str],
        skill_assessment: SkillAssessment
    ) -> LearningAgentOutput:
        """
        Fallback method if AI response parsing fails.

        Provides generic learning resources based on skill level.
        """
        print("🔄 Using fallback learning resources...")

        # Determine difficulty based on skill level
        difficulty = {
            "beginner": "beginner",
            "intermediate": "intermediate",
            "advanced": "advanced"
        }.get(skill_assessment.programming_experience, "intermediate")

        # Generate generic resources for each tool
        resources = []
        for i, tool_name in enumerate(recommended_stack[:3], 1):
            resource = LearningResource(
                title=f"{tool_name} Complete Tutorial for {difficulty.title()} Developers",
                url=f"https://youtube.com/watch?v=example{i}",  # Placeholder
                platform="YouTube",
                duration="45 min",
                difficulty=difficulty
            )
            resources.append(resource)

        learning_path = (
            f"Start by learning the basics of each tool individually. "
            f"Begin with {recommended_stack[0] if recommended_stack else 'the first tool'}, "
            f"then move to integrating them together. "
            f"Focus on building a simple project to apply what you learn."
        )

        return LearningAgentOutput(
            resources=resources,
            learning_path=learning_path
        )
