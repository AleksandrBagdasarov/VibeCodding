# 🎯 Quick Reference - Project Creation Feature

## Start Using It Now (3 Steps)

### 1. Install & Migrate
```powershell
# Install dependencies
pip install -e ".[dev]"

# Create migrations
python manage.py makemigrations project

# Apply migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

### 2. Set API Key
Add to your `.env` file:
```
OPENAI_API_KEY=sk-your-api-key-here
```

### 3. Start & Create!
```powershell
# Start server
python manage.py runserver

# Open browser to:
# http://localhost:8000/projects/create/
```

## 🌐 URLs You Can Visit

| URL | What It Does |
|-----|-------------|
| `/` | Dashboard with project stats |
| `/projects/` | List all your projects |
| `/projects/create/` | AI chat to create project |
| `/projects/{id}/` | View project details & tasks |
| `/api/projects/` | REST API - list projects |
| `/api/projects/incept/` | REST API - create with AI |
| `/api/docs/` | Interactive API documentation |
| `/admin/` | Django admin panel |

## 💻 Code Locations

| What | Where |
|------|-------|
| Models | `manager/project/models.py` |
| LLM Service | `manager/project/services/inception.py` |
| Progress Service | `manager/project/services/progress.py` |
| API Views | `manager/project/views.py` |
| Frontend Views | `manager/project/frontend_views.py` |
| Templates | `templates/project/*.html` |
| Tests | `manager/project/tests.py` |
| Admin | `manager/project/admin.py` |

## 🧪 Run Tests
```powershell
# Run all project tests
pytest manager/project/tests.py -v

# Run specific test
pytest manager/project/tests.py::TestProjectModel::test_create_project -v

# With coverage
pytest manager/project/tests.py --cov=manager.project
```

## 🔑 Key Classes

### Models
- `Project` - Main project entity
- `Task` - Individual task
- `ProjectMember` - Collaboration
- `GoalContext` - LLM context storage

### Services
- `InceptionService` - AI project creation
- `ProgressService` - Progress calculation
- `MockInceptionService` - Testing without API

### API Views
- `ProjectViewSet` - CRUD + inception
- `TaskViewSet` - Task management

## 🎨 UI Flow

1. User clicks "Create Project" → Chat interface loads
2. User types goal → AI analyzes and structures
3. System creates Project + Tasks → Redirects to detail page
4. User views progress → Can toggle task completion
5. Progress updates in real-time

## 📝 Example: Create Project via API

```python
import requests

# Get JWT token first (assuming you have one)
headers = {
    "Authorization": "Bearer YOUR_JWT_TOKEN",
    "Content-Type": "application/json"
}

# Create project with AI
data = {
    "user_input": "Build a mobile app for tracking daily habits with reminders and statistics",
    "model_version": "gpt-4"
}

response = requests.post(
    "http://localhost:8000/api/projects/incept/",
    json=data,
    headers=headers
)

project = response.json()
print(f"Created project: {project['title']}")
print(f"With {len(project['tasks'])} tasks")
```

## 🐞 Common Issues & Solutions

### "ModuleNotFoundError: No module named 'django'"
**Solution**: Install dependencies
```powershell
pip install -e ".[dev]"
```

### "No module named 'openai'"
**Solution**: OpenAI included in dependencies, just reinstall
```powershell
pip install -e ".[dev]"
```

### "OPENAI_API_KEY not set"
**Solution**: Add to `.env` file
```
OPENAI_API_KEY=sk-your-key-here
```

### "Project matching query does not exist"
**Solution**: Run migrations first
```powershell
python manage.py makemigrations project
python manage.py migrate
```

### Tests import pytest but it's not installed
**Solution**: It's in dev dependencies
```powershell
pip install -e ".[dev]"
```

## 🚀 What You Can Do Now

✅ Create projects using AI chat interface
✅ View project list with progress bars
✅ See project details with all tasks
✅ Toggle task completion with checkboxes
✅ Track progress automatically (updates in real-time)
✅ Use REST API for programmatic access
✅ View OpenAPI docs at `/api/docs/`
✅ Manage projects in Django admin

## 📊 Data Flow

```
User Input
    ↓
Frontend View (project_create.html)
    ↓
AJAX POST to /projects/create/api/
    ↓
ProjectInceptSerializer validates
    ↓
InceptionService.start_project()
    ↓
OpenAI GPT-4 API call
    ↓
Parse structured JSON response
    ↓
Create Project + Tasks + GoalContext in DB
    ↓
Return project data
    ↓
Redirect to /projects/{id}/
    ↓
Show project detail with tasks
```

## 🎯 Next Features (Module 02)

Not yet implemented but designed for:
- Story creation (project evolution tracking)
- Narrative reconciliation with LLM
- Timeline view of project changes
- Context updates based on stories

See `manager/story/readme.md` for specifications.

---

**Quick Check**: After installing, visit http://localhost:8000/ - you should see your dashboard with 0 projects. Click "Create Project" to start!
