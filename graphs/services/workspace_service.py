"""
Workspace service: version snapshots and restore.
"""

from typing import Any

from graphs.models import GraphWorkspace, WorkspaceVersion


class WorkspaceService:
    """Create version snapshots and restore workspace from a version."""

    @staticmethod
    def save_version(workspace: GraphWorkspace, comment: str = "") -> WorkspaceVersion:
        """Save current graph state as a new version (change log)."""
        snapshot: dict[str, Any] = {
            "nodes": list(workspace.nodes),
            "edges": [list(e) for e in workspace.edges],
        }
        return WorkspaceVersion.objects.create(
            workspace=workspace,
            snapshot=snapshot,
            comment=comment or "Auto-save",
        )

    @staticmethod
    def restore_version(workspace: GraphWorkspace, version: WorkspaceVersion) -> None:
        """Restore workspace graph from a previous version (overwrites current state)."""
        workspace.nodes = version.snapshot.get("nodes", [])
        workspace.edges = version.snapshot.get("edges", [])
        workspace.save(update_fields=["nodes", "edges", "updated_at"])
