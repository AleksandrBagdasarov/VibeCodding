"""Story processor service for LLM-driven task reconciliation.

This service handles the "narrative engine" that reconciles project stories
with existing tasks and generates new/modified/archived task recommendations.
"""

import json
import logging
from typing import TypedDict

from django.conf import settings
from openai import OpenAI

from manager.project.models import Project, Task
from ..models import Story

logger = logging.getLogger(__name__)


class TaskAction(TypedDict):
    """Type definition for task action recommendation."""

    action: str  # 'CREATE', 'MODIFY', 'ARCHIVE', 'KEEP'
    task_id: str | None  # Existing task ID (for MODIFY/ARCHIVE)
    title: str
    description: str
    reason: str  # Why this action is recommended


class ReconciliationResult(TypedDict):
    """Type definition for reconciliation result."""

    analysis: str  # Overall analysis of the story impact
    impact_level: str  # 'LOW', 'MEDIUM', 'HIGH'
    task_actions: list[TaskAction]
    insights: dict  # Extracted insights from the story


class StoryProcessorService:
    """Service for processing stories and reconciling tasks using LLM.

    This service analyzes how a new story/context update affects the project
    and recommends task changes.
    """

    def __init__(self, api_key: str | None = None, model: str = "gpt-4") -> None:
        """Initialize the story processor service.

        Args:
            api_key: OpenAI API key (defaults to settings.OPENAI_API_KEY)
            model: OpenAI model to use (defaults to gpt-4)

        Raises:
            ValueError: If API key is not configured
        """
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model = model

        # Validate API key
        if not self.api_key or self.api_key == "" or self.api_key == "sk-your-openai-api-key-here":
            raise ValueError(
                "OPENAI_API_KEY is not configured. "
                "Please set it in your .env file or environment variables. "
                "Get your API key from: https://platform.openai.com/api-keys"
            )

        self.client = OpenAI(api_key=self.api_key)

    def process_story(
        self,
        project: Project,
        story_content: str,
    ) -> ReconciliationResult:
        """Process a new story and generate task reconciliation recommendations.

        Args:
            project: Project the story belongs to
            story_content: The narrative update/context from user

        Returns:
            ReconciliationResult with analysis and task actions

        Raises:
            ValueError: If story content is empty
            Exception: If OpenAI API call fails
        """
        if not story_content or not story_content.strip():
            raise ValueError("Story content cannot be empty")

        logger.info(f"Processing story for project: {project.title}")

        # Gather context
        context = self._gather_project_context(project)

        # Build prompt
        prompt = self._build_reconciliation_prompt(
            goal=context["goal"],
            previous_stories=context["stories"],
            current_tasks=context["tasks"],
            new_story=story_content,
        )

        try:
            # Call OpenAI
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a project management AI assistant that helps reconcile project context changes with task lists.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=2500,
            )

            raw_response = response.choices[0].message.content
            if not raw_response:
                raise ValueError("LLM returned empty response")

            logger.info(f"Received LLM response for story processing")

            # Parse response
            result = self._parse_reconciliation_response(raw_response, context["tasks"])

            return result

        except Exception as e:
            logger.error(f"Error processing story: {e}", exc_info=True)
            raise

    def _gather_project_context(self, project: Project) -> dict:
        """Gather all relevant project context for LLM analysis.

        Args:
            project: Project to gather context for

        Returns:
            Dictionary with goal, stories, and tasks
        """
        # Get original goal
        goal_context = {
            "title": project.title,
            "description": project.description,
        }

        # Try to get LLM context from inception
        if hasattr(project, "context"):
            goal_context["milestones"] = project.context.extracted_data.get(
                "milestones", []
            )

        # Get previous stories
        previous_stories = list(
            project.stories.filter(is_processed=True)
            .order_by("created_at")
            .values("content", "llm_analysis", "created_at")[:10]  # Last 10 stories
        )

        # Get current active tasks
        current_tasks = list(
            project.tasks.filter(is_archived=False)
            .order_by("order")
            .values("id", "title", "description", "is_completed", "order")
        )

        return {
            "goal": goal_context,
            "stories": previous_stories,
            "tasks": current_tasks,
        }

    def _build_reconciliation_prompt(
        self,
        goal: dict,
        previous_stories: list,
        current_tasks: list,
        new_story: str,
    ) -> str:
        """Build the prompt for LLM reconciliation.

        Args:
            goal: Original project goal and context
            previous_stories: List of previous story updates
            current_tasks: List of current active tasks
            new_story: New story/context update

        Returns:
            Formatted prompt string
        """
        prompt = f"""# Project Reconciliation Task

## Original Goal
**Title:** {goal['title']}
**Description:** {goal['description']}

"""

        if goal.get("milestones"):
            prompt += "**Milestones:**\n"
            for milestone in goal["milestones"]:
                prompt += f"- {milestone}\n"
            prompt += "\n"

        if previous_stories:
            prompt += "## Previous Context Updates\n"
            for story in previous_stories[:5]:  # Last 5 stories
                prompt += f"- {story['content']}\n"
            prompt += "\n"

        prompt += "## Current Tasks\n"
        if current_tasks:
            for task in current_tasks:
                status = "✅" if task["is_completed"] else "⏳"
                prompt += f"{status} **[{task['id']}]** {task['title']}\n"
                if task["description"]:
                    prompt += f"   Description: {task['description']}\n"
        else:
            prompt += "No current tasks.\n"

        prompt += f"""

## New Context Update
{new_story}

---

## Your Task
Analyze how this new context update affects the project. Consider:
1. Does this change the project direction or priorities?
2. Which existing tasks are still relevant?
3. Which tasks need to be modified?
4. Which tasks should be archived (no longer relevant)?
5. What new tasks should be created?

Respond with a JSON object containing:
{{
  "analysis": "Overall analysis of how this story impacts the project (2-3 sentences)",
  "impact_level": "LOW" | "MEDIUM" | "HIGH",
  "task_actions": [
    {{
      "action": "CREATE" | "MODIFY" | "ARCHIVE" | "KEEP",
      "task_id": "existing-task-id" | null (for CREATE),
      "title": "Task title",
      "description": "Task description",
      "reason": "Why this action is recommended"
    }}
  ],
  "insights": {{
    "key_changes": ["list of key changes"],
    "new_constraints": ["list of new constraints"],
    "opportunities": ["list of new opportunities"]
  }}
}}

IMPORTANT:
- For KEEP actions, only include if the task needs no changes
- For MODIFY, include the task_id and updated title/description
- For ARCHIVE, include the task_id and reason why it's no longer relevant
- For CREATE, task_id should be null
- Impact level should reflect how much this changes the project direction

Respond ONLY with valid JSON, no markdown or explanations."""

        return prompt

    def _parse_reconciliation_response(
        self, response: str, current_tasks: list
    ) -> ReconciliationResult:
        """Parse the LLM reconciliation response.

        Args:
            response: Raw LLM response
            current_tasks: List of current tasks for validation

        Returns:
            ReconciliationResult dictionary

        Raises:
            ValueError: If response is not valid JSON or missing required fields
        """
        try:
            # Extract JSON from response
            response = response.strip()
            if response.startswith("```json"):
                response = response.split("```json")[1].split("```")[0].strip()
            elif response.startswith("```"):
                response = response.split("```")[1].split("```")[0].strip()

            data = json.loads(response)

            # Validate required fields
            required_fields = ["analysis", "impact_level", "task_actions", "insights"]
            for field in required_fields:
                if field not in data:
                    raise ValueError(f"Missing required field: {field}")

            # Validate impact level
            valid_impacts = ["LOW", "MEDIUM", "HIGH"]
            if data["impact_level"] not in valid_impacts:
                data["impact_level"] = "MEDIUM"  # Default

            # Validate task actions
            if not isinstance(data["task_actions"], list):
                raise ValueError("task_actions must be a list")

            valid_actions = ["CREATE", "MODIFY", "ARCHIVE", "KEEP"]
            task_ids = {str(task["id"]) for task in current_tasks}

            for action in data["task_actions"]:
                if action.get("action") not in valid_actions:
                    raise ValueError(f"Invalid action: {action.get('action')}")

                # Validate task_id for non-CREATE actions
                if action["action"] in ["MODIFY", "ARCHIVE", "KEEP"]:
                    if not action.get("task_id"):
                        raise ValueError(
                            f"{action['action']} action requires task_id"
                        )
                    if str(action["task_id"]) not in task_ids:
                        logger.warning(
                            f"Task ID {action['task_id']} not found in current tasks"
                        )

            logger.info(
                f"Parsed reconciliation: {data['impact_level']} impact, "
                f"{len(data['task_actions'])} actions"
            )

            return ReconciliationResult(
                analysis=data["analysis"],
                impact_level=data["impact_level"],
                task_actions=data["task_actions"],
                insights=data["insights"],
            )

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            raise ValueError(f"Invalid JSON response from LLM: {e}")
        except Exception as e:
            logger.error(f"Error parsing reconciliation response: {e}")
            raise


class MockStoryProcessorService(StoryProcessorService):
    """Mock service for testing without API calls."""

    def __init__(self) -> None:
        """Initialize mock service without API key."""
        self.model = "mock-gpt-4"

    def process_story(
        self, project: Project, story_content: str
    ) -> ReconciliationResult:
        """Return mock reconciliation result for testing.

        Args:
            project: Project the story belongs to
            story_content: Story content

        Returns:
            Mock ReconciliationResult
        """
        if not story_content or not story_content.strip():
            raise ValueError("Story content cannot be empty")

        # Get current tasks
        current_tasks = list(
            project.tasks.filter(is_archived=False).values("id", "title")
        )

        # Generate mock actions
        task_actions: list[TaskAction] = []

        # Keep first task if exists
        if current_tasks:
            task_actions.append(
                TaskAction(
                    action="KEEP",
                    task_id=str(current_tasks[0]["id"]),
                    title=current_tasks[0]["title"],
                    description="This task remains relevant",
                    reason="Aligns with new context",
                )
            )

        # Create a new task based on story
        task_actions.append(
            TaskAction(
                action="CREATE",
                task_id=None,
                title=f"Address: {story_content[:50]}",
                description=f"New task generated from story context",
                reason="New requirement from context update",
            )
        )

        return ReconciliationResult(
            analysis=f"This story introduces new context that requires some task adjustments. The core goal remains aligned.",
            impact_level="MEDIUM",
            task_actions=task_actions,
            insights={
                "key_changes": ["Context update received"],
                "new_constraints": [],
                "opportunities": ["New direction to explore"],
            },
        )
