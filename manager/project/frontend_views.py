"""Frontend views for project management UI."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import models
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .models import Project, Task
from .serializers import ProjectInceptSerializer
from .services import ProgressService


@login_required
def project_list_view(request: HttpRequest) -> HttpResponse:
    """Display list of user's projects."""
    user = request.user
    
    # Get all projects where user is owner or member
    projects = (
        Project.objects.filter(is_deleted=False)
        .filter(
            models.Q(owner=user) | models.Q(members__user=user)
        )
        .select_related("owner")
        .prefetch_related("tasks")
        .distinct()
        .order_by("-created_at")
    )
    
    # Calculate progress for each project
    project_data = []
    for project in projects:
        stats = ProgressService.get_progress_stats(project)
        project_data.append({
            "project": project,
            "progress": stats["progress_percentage"],
            "total_tasks": stats["total_tasks"],
            "completed_tasks": stats["completed_tasks"],
        })
    
    context = {
        "projects": project_data,
        "total_projects": len(project_data),
    }
    
    return render(request, "project/project_list.html", context)


@login_required
def project_detail_view(request: HttpRequest, project_id: str) -> HttpResponse:
    """Display detailed project view with story timeline."""
    user = request.user
    
    # Get project ensuring user has access
    project = get_object_or_404(
        Project.objects.filter(
            models.Q(owner=user) | models.Q(members__user=user)
        ).prefetch_related("members__user"),
        id=project_id,
        is_deleted=False,
    )
    
    # Get progress stats
    stats = ProgressService.get_progress_stats(project)
    
    # Get all stories for this project
    from manager.story.models import Story
    stories = Story.objects.filter(
        project=project
    ).select_related("author").order_by("-created_at")
    
    context = {
        "project": project,
        "stats": stats,
        "stories": stories,
        "has_stories": stories.exists(),
        "is_owner": project.owner == user,
    }
    
    return render(request, "project/project_detail.html", context)


@login_required
def project_dashboard_view(request: HttpRequest, project_id: str) -> HttpResponse:
    """Display project dashboard with Kanban board."""
    user = request.user
    
    # Get project ensuring user has access
    project = get_object_or_404(
        Project.objects.filter(
            models.Q(owner=user) | models.Q(members__user=user)
        ).prefetch_related("tasks__assigned_to", "members__user"),
        id=project_id,
        is_deleted=False,
    )
    
    # Get progress stats
    stats = ProgressService.get_progress_stats(project)
    
    # Get tasks organized by completion status (exclude archived)
    # Note: Task model only has is_completed, not a status field
    todo_tasks = project.tasks.filter(
        is_completed=False,
        is_archived=False
    ).order_by("order", "created_at")
    
    # Placeholder for in-progress (not yet implemented in Task model)
    in_progress_tasks = []
    
    done_tasks = project.tasks.filter(
        is_completed=True,
        is_archived=False
    ).order_by("-completed_at")
    
    context = {
        "project": project,
        "stats": stats,
        "todo_tasks": todo_tasks,
        "in_progress_tasks": in_progress_tasks,
        "done_tasks": done_tasks,
        "is_owner": project.owner == user,
    }
    
    return render(request, "project/project_dashboard.html", context)


@login_required
def project_create_view(request: HttpRequest) -> HttpResponse:
    """Display project creation page with LLM chat."""
    return render(request, "project/project_create.html")


@login_required
@require_http_methods(["POST"])
def project_create_api(request: HttpRequest) -> JsonResponse:
    """API endpoint for creating project with LLM (AJAX)."""
    import json
    
    try:
        # Parse JSON body
        data = json.loads(request.body)
        
        # Use serializer to create project
        serializer = ProjectInceptSerializer(
            data=data,
            context={"request": request},
        )
        
        if serializer.is_valid():
            try:
                project = serializer.save()
                return JsonResponse({
                    "success": True,
                    "project_id": str(project.id),
                    "title": project.title,
                    "redirect_url": f"/projects/{project.id}/stories/create/",
                })
            except ValueError as e:
                # Handle configuration errors (like missing API key)
                error_msg = str(e)
                if "OPENAI_API_KEY" in error_msg:
                    return JsonResponse({
                        "success": False,
                        "error": "OpenAI API key is not configured. Please contact the administrator or set OPENAI_API_KEY in your .env file.",
                        "details": error_msg,
                    }, status=500)
                else:
                    return JsonResponse({
                        "success": False,
                        "error": error_msg,
                    }, status=400)
        else:
            return JsonResponse({
                "success": False,
                "errors": serializer.errors,
            }, status=400)
            
    except ValueError as e:
        # Handle configuration errors at outer level
        error_msg = str(e)
        if "OPENAI_API_KEY" in error_msg:
            return JsonResponse({
                "success": False,
                "error": "OpenAI API key is not configured. Please contact the administrator or set OPENAI_API_KEY in your .env file.",
                "details": error_msg,
            }, status=500)
        else:
            return JsonResponse({
                "success": False,
                "error": error_msg,
            }, status=400)
    except Exception as e:
        return JsonResponse({
            "success": False,
            "error": f"An unexpected error occurred: {str(e)}",
        }, status=500)


@login_required
@require_http_methods(["POST"])
def task_toggle_view(request: HttpRequest, task_id: str) -> HttpResponse:
    """Toggle task completion (for HTMX/form submission)."""
    user = request.user
    
    # Get task ensuring user has access to the project
    task = get_object_or_404(
        Task.objects.select_related("project").filter(
            models.Q(project__owner=user) | models.Q(project__members__user=user)
        ),
        id=task_id,
    )
    
    # Toggle completion
    if task.is_completed:
        task.mark_incomplete()
        messages.success(request, f"Task '{task.title}' marked as incomplete")
    else:
        task.mark_completed()
        messages.success(request, f"Task '{task.title}' completed! 🎉")
    
    # Redirect back to project detail
    return redirect("project_detail", project_id=task.project.id)


@login_required
@require_http_methods(["POST"])
def project_delete_view(request: HttpRequest, project_id: str) -> HttpResponse:
    """Soft delete a project."""
    user = request.user
    
    # Only owner can delete
    project = get_object_or_404(
        Project,
        id=project_id,
        owner=user,
        is_deleted=False,
    )
    
    project_title = project.title
    project.soft_delete()
    
    messages.success(request, f"Project '{project_title}' has been deleted")
    return redirect("project_list")
