"""URL configuration for Story API."""

from django.urls import include, path
from rest_framework_nested import routers

from .views import StoryViewSet

# Create a nested router for stories under projects
# This will create routes like:
# /api/projects/{project_id}/stories/
# /api/projects/{project_id}/stories/{story_id}/
# /api/projects/{project_id}/stories/preview/

app_name = "story"

# Note: This will be nested under project URLs
# The parent router is defined in manager.project.urls
router = routers.SimpleRouter()
router.register(r"", StoryViewSet, basename="story")

urlpatterns = router.urls
