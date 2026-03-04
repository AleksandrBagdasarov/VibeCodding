"""Inception service for LLM-driven project creation.

This service handles the "New Project" flow by taking raw user input,
calling OpenAI, and returning a structured project proposal.

Follows SOLID principles:
- Single Responsibility: Only handles LLM interaction for project inception
- Open/Closed: Can extend with different LLM providers without modifying core logic
- Dependency Inversion: Depends on abstractions (typing) not concrete implementations
"""

import json
import logging
from typing import Any, TypedDict

from django.conf import settings
from openai import OpenAI

logger = logging.getLogger(__name__)


class ProjectData(TypedDict):
    """Type definition for project data returned by LLM."""

    title: str
    description: str
    milestones: list[str]


class InceptionService:
    """Service for creating projects using LLM analysis.

    This service abstracts away the OpenAI API calls and prompt engineering
    from the rest of the application (Dependency Inversion Principle).
    """

    def __init__(self, api_key: str | None = None, model: str = "gpt-4") -> None:
        """Initialize the inception service.

        Args:
            api_key: OpenAI API key (defaults to settings.OPENAI_API_KEY)
            model: OpenAI model to use (defaults to gpt-4)

        Raises:
            ValueError: If API key is not provided or empty
        """
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model = model
        
        # Validate API key is set
        if not self.api_key or self.api_key == "" or self.api_key == "sk-your-openai-api-key-here":
            raise ValueError(
                "OPENAI_API_KEY is not configured. "
                "Please set it in your .env file or environment variables. "
                "Get your API key from: https://platform.openai.com/api-keys"
            )
        
        self.client = OpenAI(api_key=self.api_key)

    def start_project(self, user_input: str) -> tuple[ProjectData, str]:
        """Create a project structure from user input using LLM.

        This is the main entry point for the inception flow.

        Args:
            user_input: Raw text from user describing their project/goal

        Returns:
            Tuple of (ProjectData dict, raw LLM response string)

        Raises:
            ValueError: If user input is empty or LLM returns invalid data
            Exception: If OpenAI API call fails
        """
        if not user_input or not user_input.strip():
            raise ValueError("User input cannot be empty")

        logger.info(f"Starting project inception with input length: {len(user_input)}")

        try:
            # Generate the system prompt
            system_prompt = self._build_system_prompt()

            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input},
                ],
                temperature=0.7,
                max_tokens=2000,
            )

            # Extract response
            raw_response = response.choices[0].message.content
            if not raw_response:
                raise ValueError("LLM returned empty response")

            logger.info(f"Received LLM response length: {len(raw_response)}")

            # Parse the structured data
            project_data = self._parse_llm_response(raw_response)

            return project_data, raw_response

        except Exception as e:
            logger.error(f"Error in project inception: {e}", exc_info=True)
            raise

    def _build_system_prompt(self) -> str:
        """Build the system prompt for project inception.

        Returns:
            System prompt string with instructions for LLM
        """
        return """You are a project management assistant helping users structure their goals.

Your task is to analyze the user's input and extract the project GOAL (not tasks yet).

You must respond with a JSON object containing:
- "title": A clear, concise project title (max 100 characters)
- "description": A detailed project description explaining what the user wants to achieve (2-3 sentences)
- "milestones": An array of 3-5 major milestones that define success

NOTE: Do NOT generate tasks yet. Tasks will be created later based on the user's story/context.

Example response format:
{
  "title": "Launch E-commerce Platform",
  "description": "Build and deploy a full-featured e-commerce platform with payment integration and inventory management to sell handmade crafts online.",
  "milestones": [
    "Complete design and architecture",
    "Build MVP with core features",
    "Launch beta version with early users",
    "Deploy to production",
    "Reach 100 active customers"
  ]
}

IMPORTANT: Respond ONLY with valid JSON. No markdown, no explanations, just the JSON object."""

    def _parse_llm_response(self, response: str) -> ProjectData:
        """Parse the LLM response into structured project data.

        Args:
            response: Raw response from LLM

        Returns:
            ProjectData dictionary

        Raises:
            ValueError: If response is not valid JSON or missing required fields
        """
        try:
            # Try to extract JSON from response (in case LLM adds markdown)
            response = response.strip()
            if response.startswith("```json"):
                response = response.split("```json")[1].split("```")[0].strip()
            elif response.startswith("```"):
                response = response.split("```")[1].split("```")[0].strip()

            data = json.loads(response)

            # Validate required fields
            required_fields = ["title", "description", "milestones"]
            for field in required_fields:
                if field not in data:
                    raise ValueError(f"Missing required field: {field}")

            # Validate data types
            if not isinstance(data["title"], str) or not data["title"].strip():
                raise ValueError("Title must be a non-empty string")

            if not isinstance(data["description"], str) or not data["description"].strip():
                raise ValueError("Description must be a non-empty string")

            if not isinstance(data["milestones"], list) or len(data["milestones"]) == 0:
                raise ValueError("Milestones must be a non-empty list")

            logger.info(
                f"Parsed project goal: {data['title']} "
                f"with {len(data['milestones'])} milestones"
            )

            return ProjectData(
                title=data["title"],
                description=data["description"],
                milestones=data["milestones"],
            )

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            raise ValueError(f"Invalid JSON response from LLM: {e}")
        except Exception as e:
            logger.error(f"Error parsing LLM response: {e}")
            raise


class MockInceptionService(InceptionService):
    """Mock service for testing without API calls.

    This follows the Open/Closed Principle: we can extend InceptionService
    without modifying it.
    """

    def __init__(self) -> None:
        """Initialize mock service without API key."""
        # Skip parent __init__ to avoid needing API key
        self.model = "mock-gpt-4"

    def start_project(self, user_input: str) -> tuple[ProjectData, str]:
        """Return mock project data for testing.

        Args:
            user_input: User input (used to generate mock title)

        Returns:
            Tuple of (ProjectData dict, mock response string)
        """
        if not user_input or not user_input.strip():
            raise ValueError("User input cannot be empty")

        # Generate mock data
        project_data: ProjectData = {
            "title": f"Mock Project: {user_input[:50]}",
            "description": "This is a mock project generated for testing purposes.",
            "milestones": [
                "Planning and research",
                "Development phase",
                "Testing and QA",
                "Launch and deployment",
            ],
        }

        mock_response = json.dumps(project_data, indent=2)
        return project_data, mock_response
