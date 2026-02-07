from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GraphWorkspaceViewSet, RunMSTAPIView

router = DefaultRouter()
router.register(r"workspaces", GraphWorkspaceViewSet, basename="workspace")

urlpatterns = [
    path("", include(router.urls)),
    path("mst/run/", RunMSTAPIView.as_view(), name="api-mst-run"),
]
