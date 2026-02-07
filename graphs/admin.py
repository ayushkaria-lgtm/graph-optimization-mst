from django.contrib import admin
from .models import GraphWorkspace, WorkspaceVersion


@admin.register(GraphWorkspace)
class GraphWorkspaceAdmin(admin.ModelAdmin):
    list_display = ["name", "workspace_id", "updated_at"]
    search_fields = ["name"]
    readonly_fields = ["workspace_id", "created_at", "updated_at"]


@admin.register(WorkspaceVersion)
class WorkspaceVersionAdmin(admin.ModelAdmin):
    list_display = ["workspace", "created_at", "comment"]
    list_filter = ["workspace"]
