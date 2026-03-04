# 🏗️ Module 02: The Narrative Engine (Goal + Story = Tasks)

- each time the conversation with the user should be analyzed, and llm will save a "notes" from conversation as "story"
the list of editable objects, that is used as a context for creating tasks.

## 1. System Vision: The "Dynamic Pivot"

When a project is opened, the user isn't just looking at a list; they are looking at an evolving story.

* **The Goal (Static):** The ultimate destination (e.g., "Open a Bakery").
* **The Story (Dynamic):** A collection of "Status Updates" or "Pivots" that change the project's trajectory.
* **The Smart Tasks (Output):** The actual Kanban items that are regenerated or adjusted based on the latest Story.

---

## 2. Technical Architecture (Data Models)

### Data Models (Django)

* **`Story`**:
* `project` (FK)
* `content` (Text): The raw update from the user.
* `impact_level` (Enum): Low, Medium, High (determined by AI).
* `created_at`: To maintain a timeline of how the project evolved.


* **`SmartTask`**:
* Now includes a `derived_from_story` (FK, Nullable) to track *why* a task exists.



### Service Layer (The Reconciliation Logic)

* **`StoryProcessorService`**:
1. Receives new text from the user.
2. Fetches the **Goal Context** + **Previous Stories**.
3. Calls OpenAI to identify: "Does this story change our tasks?"
4. **Output:** A list of New, Modified, or Obsolete tasks.



---

## 3. The `plan.md` for Module 02

```markdown
# PLAN: The Narrative & Refactoring Engine
**Goal:** Implement "Stories" as a way to update project context and refactor tasks.

## 1. Narrative Schema (SOLID)
- Implement `Story` model.
- Link `Story` to `Project`.
- Add a `version` or `timestamp` to Tasks to handle "Refactoring" history.

## 2. The Reconciliation Service (The "Brain")
- Create `services/llm/reconciler.py`.
- **Interface:** `process_story(project_id, user_story_text)`.
- **Logic:** - Input: {Original Goal} + {Existing Tasks} + {New Story}.
    - AI Prompt: "Given the new update [Story], which current tasks are invalid? What new tasks are needed?"

## 3. API Endpoints
- `POST /api/projects/{id}/stories/`: Submit a new story/update.
- `GET /api/projects/{id}/timeline/`: View the history of Goal + Stories.

## 4. TDD Strategy
- **Integration Test:** - Setup: Project "Run Marathon" with Task "Buy Shoes".
    - Action: User submits Story "I broke my leg."
    - Assert: AI marks "Buy Shoes" as 'Postponed' and adds Task "Physical Therapy".

```

---

## 4. UI/UX: The "Story Timeline"

* **The Feed:** On the project page, there is a "Story Feed" (like a news feed).
* **The Impact Visual:** When a story is added, the UI shows a "Refactoring..." animation on the Kanban board as the LLM shifts the tasks around.
* **KISS Principle:** The user shouldn't have to manually delete tasks. They just tell the "Story," and the AI proposes the cleanup.

---

## 5. Coding Guardrails (Instructions for LLM)

* **SOLID Audit:** Use the **Strategy Pattern** for Task Refactoring. The logic that decides *how* to change a task should be separate from the logic that *saves* the task.
* **KISS Check:** Don't over-complicate version control. For the MVP, simply "Archive" old tasks and create new ones when a major Story changes the project direction.
* **Quality Check:**
* `mypy .` must validate that the `Story` content is never empty.
* `manage.py check` for database integrity (Foreign Key constraints).



---

## 6. `selfcheck.md` Template

* [ ] Does the AI acknowledge the "Original Goal" when processing a new "Story"?
* [ ] Are we preventing "Context Drift" (where the AI forgets the goal because the stories are too long)?
* [ ] Can a user "Edit" a story if the AI misunderstood the update?


### Next Step
* 🏗️ Module 03 (board): Smart Task Engine (DAG)