"""
URL configuration for Cognitive Project Manager.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from manager.project import frontend_views as project_frontend_views
from manager.story import frontend_views as story_frontend_views

from . import frontend_views

# API URL patterns
api_patterns = [
    # Authentication & User Management
    path("auth/", include("manager.user.urls")),
    
    # Project Management
    path("projects/", include("manager.project.urls")),
    
    # TODO: Add other API endpoints
    # path("stories/", include("manager.story.urls")),
    # path("tasks/", include("manager.board.urls")),
]

urlpatterns = [
    # Frontend Pages - Home & Auth
    path("", frontend_views.home_view, name="home"),
    path("login/", frontend_views.login_view, name="login"),
    path("register/", frontend_views.register_view, name="register"),
    path("logout/", frontend_views.logout_view, name="logout"),
    path("profile/", frontend_views.profile_view, name="profile"),
    path("change-password/", frontend_views.change_password_view, name="change_password"),
    
    # Frontend Pages - Projects
    path("projects/", project_frontend_views.project_list_view, name="project_list"),
    path("projects/create/", project_frontend_views.project_create_view, name="project_create"),
    path("projects/create/api/", project_frontend_views.project_create_api, name="project_create_api"),
    path("projects/<uuid:project_id>/", project_frontend_views.project_detail_view, name="project_detail"),
    path("projects/<uuid:project_id>/dashboard/", project_frontend_views.project_dashboard_view, name="project_dashboard"),
    path("projects/<uuid:project_id>/delete/", project_frontend_views.project_delete_view, name="project_delete"),
    path("tasks/<uuid:task_id>/toggle/", project_frontend_views.task_toggle_view, name="task_toggle"),
    
    # Frontend Pages - Stories
    path("projects/<uuid:project_id>/stories/", story_frontend_views.story_timeline_view, name="story_timeline"),
    path("projects/<uuid:project_id>/stories/create/", story_frontend_views.story_create_view, name="story_create"),
    path("projects/<uuid:project_id>/stories/create/api/", story_frontend_views.story_create_api, name="story_create_api"),
    path("projects/<uuid:project_id>/stories/preview/api/", story_frontend_views.story_preview_api, name="story_preview_api"),
    path("projects/<uuid:project_id>/stories/<uuid:story_id>/", story_frontend_views.story_detail_view, name="story_detail"),
    path("projects/<uuid:project_id>/stories/<uuid:story_id>/update/", story_frontend_views.story_update_view, name="story_update"),
    path("projects/<uuid:project_id>/stories/<uuid:story_id>/update/api/", story_frontend_views.story_update_api, name="story_update_api"),
    path("projects/<uuid:project_id>/stories/<uuid:story_id>/delete/", story_frontend_views.story_delete_view, name="story_delete"),
    path("stories/<uuid:story_id>/apply/", story_frontend_views.story_apply_changes_api, name="story_apply_changes"),
    
    # Django Admin
    path("admin/", admin.site.urls),
    
    # API
    path("api/", include(api_patterns)),
    
    # API Documentation (OpenAPI 3)
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)