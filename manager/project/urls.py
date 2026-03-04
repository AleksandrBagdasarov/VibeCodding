"""URL configuration for project app."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views
from manager.story.views import StoryViewSet

app_name = "project"

# API router
router = DefaultRouter()
router.register(r"", views.ProjectViewSet, basename="project")

urlpatterns = [
    # API endpoints
    path("api/", include(router.urls)),
    
    # Nested task endpoints
    path(
        "api/<uuid:project_id>/tasks/",
        views.TaskViewSet.as_view({"get": "list", "post": "create"}),
        name="project-tasks",
    ),
    path(
        "api/<uuid:project_id>/tasks/<uuid:id>/",
        views.TaskViewSet.as_view({
            "get": "retrieve",
            "put": "update",
            "patch": "partial_update",
            "delete": "destroy",
        }),
        name="project-task-detail",
    ),
    path(
        "api/<uuid:project_id>/tasks/<uuid:id>/toggle-complete/",
        views.TaskViewSet.as_view({"post": "toggle_complete"}),
        name="project-task-toggle",
    ),
    
    # Nested story endpoints
    path(
        "api/<uuid:project_pk>/stories/",
        StoryViewSet.as_view({"get": "list", "post": "create"}),
        name="project-stories",
    ),
    path(
        "api/<uuid:project_pk>/stories/<uuid:pk>/",
        StoryViewSet.as_view({"get": "retrieve"}),
        name="project-story-detail",
    ),
    path(
        "api/<uuid:project_pk>/stories/preview/",
        StoryViewSet.as_view({"post": "preview"}),
        name="project-story-preview",
    ),
]
