# Story Feature Implementation Guide

## Overview

The **Story** feature is now fully integrated into the Cognitive Project Manager! This feature allows users to add narrative updates and context changes to projects, which are then analyzed by AI to reconcile tasks automatically.

## 🎯 What Problem Does It Solve?

Projects evolve over time. Original goals and plans face unexpected changes:
- Team member availability changes
- Budget constraints emerge
- Priorities shift
- New information surfaces

The Story feature lets you document these changes and have AI automatically update your task list to reflect the new reality.

## 📋 Features Implemented

### 1. **Story Model** ([manager/story/models.py](manager/story/models.py))
- Tracks narrative updates with impact levels (LOW/MEDIUM/HIGH)
- Stores LLM analysis and extracted insights
- Counts task impacts (created/modified/archived)
- Links to project and author

### 2. **Task Reconciliation** ([manager/story/services/processor.py](manager/story/services/processor.py))
- `StoryProcessorService` - AI-powered task reconciliation
- Analyzes story impact on existing tasks
- Recommends task actions: CREATE, MODIFY, ARCHIVE, or KEEP
- Provides reasoning for each recommendation

### 3. **API Endpoints**
- `POST /api/projects/{id}/stories/` - Create and process story
- `GET /api/projects/{id}/stories/` - List project stories
- `GET /api/projects/{id}/stories/{id}/` - Get story details
- `POST /api/projects/{id}/stories/preview/` - Preview impact without saving

### 4. **Frontend UI**
- **Story Timeline** ([/projects/{id}/stories/](manager/story/templates/story/story_timeline.html)) - View all stories chronologically
- **Story Creation** ([/projects/{id}/stories/create/](manager/story/templates/story/story_create.html)) - Add new stories with AI analysis
- **Story Feed** ([_story_feed.html](manager/story/templates/story/_story_feed.html)) - Recent stories widget (embeddable in project detail)

### 5. **Admin Interface** ([manager/story/admin.py](manager/story/admin.py))
- List view with impact badges
- Read-only LLM analysis field
- Task impact counters
- Filtering and search

## 🚀 How to Use

### Adding a Story

1. Navigate to a project
2. Click "Add Story" or go to `/projects/{id}/stories/create/`
3. Describe what changed (minimum 10 characters)
4. Choose one of two options:
   - **Preview Impact**: See recommendations before applying
   - **Analyze & Save**: Create story and optionally auto-apply changes

### Example Stories

```
"I broke my leg and can't work weekends anymore"
→ Impact: HIGH
→ Actions: Extend deadlines, redistribute weekend tasks

"Budget got cut in half, need to reduce scope"
→ Impact: HIGH
→ Actions: Archive non-essential tasks, merge similar tasks

"Client approved design early, we can skip iteration phase"
→ Impact: MEDIUM
→ Actions: Archive design review tasks, move to implementation

"New team member joined with React expertise"
→ Impact: LOW
→ Actions: Reassign frontend tasks, add knowledge transfer task
```

## 🔧 Technical Details

### Story Processing Flow

```
1. User submits story content
   ↓
2. StoryProcessorService.process_story()
   ↓
3. Gather context:
   - Original project goal
   - Previous stories (last 10)
   - Current active tasks
   ↓
4. Call GPT-4 with reconciliation prompt
   ↓
5. Parse structured JSON response:
   {
     "analysis": "Impact summary",
     "impact_level": "LOW|MEDIUM|HIGH",
     "task_actions": [
       {"action": "CREATE", "title": "...", "reason": "..."},
       {"action": "MODIFY", "task_id": "...", "reason": "..."},
       {"action": "ARCHIVE", "task_id": "...", "reason": "..."},
       {"action": "KEEP", "task_id": "...", "reason": "..."}
     ],
     "insights": {"key": "value"}
   }
   ↓
6. If auto_apply_changes=true:
   - Create new tasks
   - Modify existing tasks
   - Archive obsolete tasks
   - Update story counters
```

### Database Schema

```sql
-- Story table
CREATE TABLE story (
    id UUID PRIMARY KEY,
    project_id UUID REFERENCES project(id),
    content TEXT NOT NULL,
    impact_level VARCHAR(10) DEFAULT 'LOW',
    author_id UUID REFERENCES user(id),
    llm_analysis TEXT,
    extracted_insights JSONB,
    tasks_created INTEGER DEFAULT 0,
    tasks_modified INTEGER DEFAULT 0,
    tasks_archived INTEGER DEFAULT 0,
    is_processed BOOLEAN DEFAULT FALSE,
    processed_at TIMESTAMP,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- Updated Task table
ALTER TABLE task ADD COLUMN derived_from_story_id UUID REFERENCES story(id);
ALTER TABLE task ADD COLUMN is_archived BOOLEAN DEFAULT FALSE;
ALTER TABLE task ADD COLUMN archived_at TIMESTAMP;
ALTER TABLE task ADD COLUMN archive_reason TEXT;
```

### URL Routes

```python
# Frontend
/projects/{id}/stories/                  # Timeline view
/projects/{id}/stories/create/           # Create story
/projects/{id}/stories/create/api/       # AJAX endpoint
/projects/{id}/stories/preview/api/      # Preview endpoint
/stories/{id}/apply/                     # Apply changes endpoint

# API (for external integrations)
/api/projects/{id}/stories/              # List/Create (REST)
/api/projects/{id}/stories/{id}/         # Retrieve (REST)
/api/projects/{id}/stories/preview/      # Preview (custom action)
```

## 🧪 Testing

### Running Migrations

```bash
# Create migrations
python manage.py makemigrations story

# Apply migrations
python manage.py migrate story
```

### Manual Testing Checklist

1. ✅ Create a project with tasks
2. ✅ Add a story with context change
3. ✅ Preview impact analysis
4. ✅ Verify recommended task changes are sensible
5. ✅ Apply changes and verify tasks updated
6. ✅ Check story timeline shows all stories
7. ✅ Verify task provenance (derived_from_story link)
8. ✅ Test with OpenAI API key missing (should show error)
9. ✅ Test with very short story (< 10 chars, should reject)
10. ✅ Test auto-apply vs manual approval workflow

### Admin Interface Testing

1. ✅ Navigate to `/admin/story/story/`
2. ✅ Verify impact badges show correct colors
3. ✅ Check task impact counters display
4. ✅ Search for stories by content/project
5. ✅ Filter by impact level and processing status

## 🎨 UI Design

The Story feature follows the n8n-inspired design system:
- **Primary Color**: #FF6C37 (orange)
- **Font**: Inter, sans-serif fallback
- **Cards**: White with subtle shadows
- **Impact Badges**: Color-coded (Red=HIGH, Yellow=MEDIUM, Green=LOW)
- **Timeline**: Vertical line with story items

## 🔒 Permissions

- **View Stories**: Any project member
- **Create Stories**: Any project member
- **Delete Stories**: Project owner only (via admin)
- **Apply Changes**: Any project member (since it's their own story)

## 🚧 Future Enhancements

- [ ] Story editing (currently immutable)
- [ ] Story comments/discussions
- [ ] Story templates for common scenarios
- [ ] Bulk story import from meeting notes
- [ ] Story analytics dashboard
- [ ] Email notifications when stories create tasks
- [ ] Story diff view (before/after task state)
- [ ] Integration with calendar events
- [ ] Story voting/prioritization

## 📚 Related Documentation

- [Story Model Spec](manager/story/README.md)
- [Project Module Spec](manager/project/README.md)
- [API Documentation](http://localhost:8000/api/docs/)
- [Style Guide](STYLE_GUIDE.md)

## 🐛 Troubleshooting

### Error: "OpenAI API key is not configured"

**Solution**: Set your API key in `.env`
```bash
OPENAI_API_KEY=sk-your-actual-key-here
```

### Stories not appearing in timeline

**Check**:
1. Is `is_processed=True`?
2. Is the project ID correct?
3. Are you logged in as a project member?

### Task changes not applying

**Check**:
1. Was `auto_apply_changes=true`?
2. Did you click "Apply These Changes" in preview?
3. Check admin for story `tasks_*` counters
4. Look for error messages in browser console

### "Special characters must be escaped" errors

These are HTML linter warnings from Django template syntax. They don't affect functionality. Django templates handle escaping automatically.

## 📝 Code Examples

### Creating a Story via API

```python
import requests

response = requests.post(
    "http://localhost:8000/api/projects/{project_id}/stories/",
    json={
        "content": "Budget increased by 50%, can add more features",
        "auto_apply_changes": True
    },
    headers={"Authorization": f"Bearer {jwt_token}"}
)

print(response.json())
# {
#   "id": "...",
#   "impact_level": "HIGH",
#   "llm_analysis": "...",
#   "tasks_created": 3,
#   "tasks_modified": 2,
#   ...
# }
```

### Previewing Story Impact

```python
response = requests.post(
    "http://localhost:8000/api/projects/{project_id}/stories/preview/",
    json={"content": "Team member left, need to reassign tasks"},
    headers={"Authorization": f"Bearer {jwt_token}"}
)

print(response.json())
# {
#   "analysis": "...",
#   "impact_level": "HIGH",
#   "task_actions": [...],
#   "insights": {...}
# }
```

## ✅ Done!

The Story feature is fully implemented and ready to use. It fills the critical gap between static project goals and dynamic task execution, making the Cognitive Project Manager truly adaptive to changing contexts.
