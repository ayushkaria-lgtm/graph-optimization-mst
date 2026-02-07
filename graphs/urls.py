from django.urls import path
from . import views

app_name = "graphs"

urlpatterns = [
    path("", views.index, name="index"),
    path("workspace/new/", views.workspace_create, name="workspace_create"),
    path("workspace/<uuid:workspace_id>/", views.workspace_detail, name="workspace_detail"),
    path("workspace/<uuid:workspace_id>/update/", views.workspace_update_graph, name="workspace_update_graph"),
    path("workspace/<uuid:workspace_id>/restore/<int:version_pk>/", views.workspace_restore_version, name="workspace_restore_version"),
    path("workspace/<uuid:workspace_id>/run-mst/", views.workspace_run_mst, name="workspace_run_mst"),
]
