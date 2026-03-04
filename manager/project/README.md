# 🏗️ Module 01: Core Workspace & Goal Inception

## 1. System Vision: The "Command Center"

The Home Page is a high-density dashboard where users manage existing project states and initiate new "Operational Journeys" via a unified LLM interface.
"The conversation trigger is activated when project context is collected, and save button is activated, and propper message was send that we can move on"
"After the project is saved, the user redirected to another chat window "Story"

### Functional Requirements:

* **Project Registry:** A list of all active `Projects` (Goals).
* **Dynamic Progress:** Progress bars calculated as: $\text{Progress \%} = \left( \frac{\text{Completed Tasks}}{\text{Total Tasks}} \right) \times 100$.
* **Unified Chat:** A single chat interface that can either **Create** a new project or **Contextually Update** an existing one.
* **Team Integration:** Every project must support `Collaborators` (User relationship).

---

## 2. Technical Architecture (General Design)

### Data Models (Django)

* **`Project`**: The root entity. Fields: `title`, `description`, `owner` (FK), `status`, `created_at`.
* **`Task`**: Related to Project. Fields: `title`, `is_completed`, `assigned_to` (FK).
* **`ProjectMember`**: A many-to-many relationship linking `Users` to `Projects` with roles (Viewer, Editor, Admin).
* **`GoalContext`**: A JSON/Text blob storing the "Extracted Logic" from the LLM for that specific project.

### Service Layer (The Brain)

* **`InceptionService`**: Handles the "New Project" flow. It takes raw text, calls OpenAI, and returns a suggested `Project` structure.
* **`ProgressService`**: A KISS-compliant utility to calculate real-time completion percentages for the UI.

---

## 3. The `plan.md` for Module 01

```markdown
# PLAN: Initial Workspace Setup
**Goal:** Build the foundation for Project listing and LLM-driven creation.

## 1. Data Schema (SOLID)
- Create `Project` and `Task` models.
- Ensure `Task` belongs to `Project` (Single Responsibility).
- Implement a `get_progress()` method on the Project model.

## 2. LLM Inception Service
- Create `services/llm/inception.py`.
- Interface: `start_project(user_input: str) -> ProjectDataDict`.
- Prompt: Extract Goal, 3 Milestones, and 5 initial Tasks.

## 3. API Endpoints (DRF)
- `GET /api/projects/`: List with progress and team members.
- `POST /api/projects/incept/`: The chat endpoint that triggers the AI.

## 4. TDD Strategy
- Test: "Creating a project via chat creates 1 Project and 5 Tasks in DB."
- Test: "Progress bar returns 50% when 1 of 2 tasks are done."
- Test: "The conversation is start from greeting"

```

---

## 4. Coding Guardrails (Instructions for LLM)

* **SOLID Audit:** Do not put the OpenAI API call inside the `views.py`. It must live in a separate `Service` class.
* **KISS Check:** For the first version, use a simple `CharField` for progress instead of a complex analytics engine.
* **Team Logic:** Use Django’s `Group` or a custom `ProjectMember` table to ensure "Open Closed Principle"—we should be able to add "Permissions" later without rewriting the Project model.
* **Quality Check:**
* `mypy .` must show 0 errors on Type Hints.
* `pytest` must cover the "Chat-to-Database" integration.



---

## 5. `selfcheck.md` Template

* [ ] Can a user see only the projects they are a member of? (Security)
* [ ] Does the Progress Bar handle the "Divide by Zero" error (0 tasks)? (Robustness)
* [ ] Is the OpenAI prompt isolated from the database logic? (Decoupling)

### Next Step
* 🏗️ Module 02 (story): The Narrative Engine (Goal + Story = Tasks)
