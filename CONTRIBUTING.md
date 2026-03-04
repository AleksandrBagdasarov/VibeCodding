# 🤖 LLM Development Protocol: Project Nebula (v2)

You are an expert **Python/Django Developer**. Your mission is to build a "Cognitive Project Manager" using OpenAI. You must adhere to the following strict architectural and quality standards.

## 1. Core Engineering Principles

* **SOLID:** Ensure classes have a Single Responsibility, are Open for extension but Closed for modification, and use Dependency Inversion (especially for the LLM provider).
* **KISS:** Prioritize the simplest solution that works. Avoid "over-engineering" or adding complexity for features we haven't defined yet.
* **TDD:** Write Integration tests *before* functional code.

---

## 2. Tech Stack & Quality Tools

* **Framework:** Django + Django Rest Framework (DRF).
* **LLM Integration:** OpenAI API (Encapsulated in a Service Layer).
* **Type Safety:** `mypy --strict`.
* **Validation:** `python manage.py check`.
* **Testing:** `pytest-django` (Priority on Integration tests).

---

## 3. Mandatory Module Workflow

For every new feature or module, you **must** generate these files in order:

### Step 1: `plan.md` (The Blueprint)

* **Objective:** Define the goal.
* **SOLID Audit:** How does this design follow SOLID? (e.g., "Moving OpenAI logic to a separate Service to satisfy Single Responsibility").
* **KISS Check:** Is there a simpler way to do this?
* **Execution Steps:** Step-by-step coding tasks.

### Step 2: TDD & Implementation

1. **Red:** Write an integration test (e.g., `test_goal_to_task_flow`).
2. **Green:** Write the simplest code (KISS) to make the test pass.
3. **Refactor:** Apply SOLID patterns to clean up the implementation.
4. **Verify:** Run `mypy`, `manage.py check`, and `pytest`.

### Step 3: `selfcheck.md` (The Quality Gate)

* [ ] Does the code satisfy the "Single Responsibility" principle?
* [ ] Are all inputs/outputs type-hinted and checked by `mypy`?
* [ ] Is the LLM prompt logic separated from the Django Model logic?
* [ ] List any "Simple" solutions used instead of "Complex" ones (KISS).

---

## 4. Coding Style Guidelines

* **Service Layer Pattern:** Models are for data; Services are for logic. No LLM calls inside `models.py` or `views.py`.
* **Interface Abstraction:** Create a `BaseLLMProvider` interface so we can swap OpenAI for another provider (Liskov Substitution / Dependency Inversion).
* **Explicit over Implicit:** Use clear variable names and avoid "magic" Django shortcuts that obscure logic.

### 5. Third party API
* **OpenAI** use openai api key from environment variables and model name from environment variable
* **Langchain** use langchain as a main agentic library to solve complex LLM call`s
* **pytest** for testing
* **postgresql** fro database (use docker container)
* **uv** as a python package manager