# 🏗️ Module 03: Smart Task Engine (DAG)

- to a generate task by llm "project" + ["story", "story"] is used as a context, when we create a child task from task as a context used

("project" + [story, story], + ["parent task"])

## 1. System Vision: The Executable Graph

This module transforms static project plans into a dynamic, interconnected web of tasks. Each task is a "S.M.A.R.T" tasks that can be performed by a Human or an LLM, inheriting context from multiple parent nodes.

### Core Architectural Pillars:

* **The DAG Structure:** Tasks are linked in a Directed Acyclic Graph (Multi-parent, Multi-child).
* **The Performer Logic:** Tasks assigned to `GPT` can be executed automatically using the results of all prerequisite parent tasks as context.
* **The Healing Mechanism:** If a node is deleted, the system automatically bridges the gap by connecting all its parents to all its children.

---

## 2. Technical Data Schema (Django)

### `SmartTask` Model

* **Identification:** `uuid`, `title`, `description`.
* **Execution Fields:** * `performer_type`: `Enum(HUMAN, LLM)`.
* `status`: `Enum(TODO, IN_PROGRESS, REVIEW, DONE)`.
* `priority`: `Enum(LOW, MEDIUM, HIGH, BLOCKER)`.


* **Relationships:**
* `dependencies`: `ManyToManyField('self', symmetrical=False, related_name='dependents')`.


* **AI Metadata (Nullable):**
* `llm_model`, `token_usage`, `cost`, `prompt_snapshot`.



### `TaskResult` Model

* **Link:** `OneToOneField(SmartTask)`.
* **Content:** `result_text` (Markdown), `attachments` (File/Link list).
* **Validation:** Requires at least a short description to mark a task as `DONE`.

---

## 3. The "Heal-on-Delete" Algorithm

To maintain project flow, the system must implement the following logic upon task deletion:

1. **Extract:** List all `Parents` ($P$) and all `Children` ($C$) of the target task.
2. **Cross-Connect:** For every child $C_i$, add every parent $P_j$ to its `dependencies`.
3. **Clean:** Remove the target task.

---

## 4. LLM Execution & Context Assembly

When a task is set to `performer_type = LLM`, the `ExecutionService` gathers the following "Context Packet":

* **Global Context:** The initial **Goal** and all relevant **Stories**.
* **Local Context:** The `TaskResult` text and data from **all immediate parent tasks**.
* **Task Specifics:** The `description` and `expected_result` of the current task.

---

## 5. UI/UX: The Dual-View Interface

### View A: The Execution Board (Kanban)

* **Interactive:** Drag-and-drop status changes.
* **Actionable:** Tasks with `performer_type: LLM` feature a **⚡ Proceed** button.
* **Feedback:** Real-time logging of LLM "thoughts" via comments.

### View B: The Blueprint (DAG Visualizer)

* **Layout:** Left-to-Right flow (Completed $\rightarrow$ Todo).
* **Connectivity:** Visualizes multiple dependency lines.
* **Zoom/Pan:** High-level overview of the "Project Map."
* **Read-Only:** Purely for progress tracking and strategic visualization.

---

## 6. Development Instructions (For the LLM Coder)

### Coding Standards:

* **SOLID:** Use a `TaskExecutorStrategy` to handle different LLM models or Human-only tasks.
* **KISS:** For the DAG visualization, use `React Flow` with a standard `dagre` layout.
* **Cycle Detection:** Implement a check on `dependencies.add()` to ensure Task A cannot depend on Task B if B already depends on A.

### TDD Strategy:

1. **Test Case 1 (Cycle Prevention):** Assert that creating a loop (A $\to$ B $\to$ A) raises a `ValidationError`.
2. **Test Case 2 (Chain Healing):** Create A $\to$ B $\to$ C. Delete B. Assert A is now a parent of C.
3. **Test Case 3 (Context Assembly):** Verify that the prompt sent to OpenAI contains the results of all direct parents.

---

## 7. `selfcheck.md` Quality Gate

* [ ] Does every LLM-performed task update the `cost` and `token_usage` fields?
* [ ] Is the "Proceed" button disabled if any parent task is not `DONE`?
* [ ] Does the "Blueprint" view correctly render multi-parent nodes without overlapping lines?
* [ ] Is the `TaskResult` object created automatically when a task moves to `DONE`?

---

### Next Step
