## 🎨 Project Nebula Style Guide (Inspired by n8n)

### 1. The Color Palette

n8n uses a clean, "clinical" white/gray base with very specific "Action" colors.

| Element | Hex Code | Purpose |
| --- | --- | --- |
| **Primary Orange** | `#FF6C37` | Primary Actions, "Proceed" buttons, and LLM nodes. |
| **Deep Charcoal** | `#1A1A1A` | Primary text and headings. |
| **Soft Gray** | `#F7F7F7` | The "Canvas" background for the Blueprint view. |
| **Node Border** | `#D1D1D1` | Thin, crisp borders for tasks and cards. |
| **Success Green** | `#00C16A` | "Completed" task status and result badges. |

### 2. Typography

* **Font Stack:** Inter, system-ui, sans-serif.
* **Weight:** Use `Regular (400)` for descriptions and `Semi-bold (600)` for Task Titles.
* **Sizing:** Keep text small and crisp (13px or 14px) to maximize the "Command Center" feel.

### 3. Component Aesthetics (The "Node" Look)

To match n8n’s "Connectable" feel:

* **Cards:** White background, **1px border** (not shadow), and a slight border-radius (8px).
* **The Blueprint:** Use a **Dot Grid** background on your canvas.
* *CSS Hint:* `background-image: radial-gradient(#d7d7d7 1px, transparent 0); background-size: 24px 24px;`


* **Edges/Connections:** Use "Step" or "Smooth Step" lines (90-degree angles) rather than straight diagonal lines.

---

## 4. UI Icons & Visual Cues

n8n uses icons to differentiate "Node Types." In Project Nebula, we use icons to differentiate **Performer Types**:

* **User Tasks:** A simple "Person" icon (outline style).
* **LLM Tasks:** A "Sparkle" or "Brain" icon in **n8n Orange**.
* **Status:** Use a "Dot" system. (Empty = Todo, Pulsing Orange = LLM Working, Solid Green = Done).

---

## 5. Layout & Spacing

* **Tight Padding:** n8n doesn't waste space. Use a 4px/8px/16px spacing scale.
* **Side Panels:** When a user clicks a task in the Blueprint, it should open a **Right-Side Drawer** (Slide-over) rather than a modal, just like n8n's node configuration panel.

---

## 6. CSS Global Variable Setup (Tailwind / CSS Vars)

Add this to your `globals.css` to align the LLM coder with the n8n vibe:

```css
:root {
  --n8n-orange: #FF6C37;
  --n8n-bg: #F7F7F7;
  --n8n-border: #D1D1D1;
  --n8n-text: #1A1A1A;
  --n8n-node-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.blueprint-canvas {
  background-color: var(--n8n-bg);
  background-image: radial-gradient(var(--n8n-border) 1px, transparent 0);
  background-size: 20px 20px;
}

```

---


> "Follow the n8n style guide for all UI components. Use a dot-grid background for the Blueprint view, 1px solid borders for all cards, and the specific #FF6C37 orange for all AI-related actions and active nodes. Prioritize a 'Right-Side Drawer' for task details to keep the workspace visible."
