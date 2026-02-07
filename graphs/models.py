"""
Graph Workspace and version history models.

No user/authentication; workspaces are identified by unique ID in URL.
"""

import uuid
from django.db import models


def _default_nodes():
    return []


def _default_edges():
    return []


class GraphWorkspace(models.Model):
    """
    A workspace containing a single graph (nodes + edges with weights).
    Identified by unique workspace_id in URL for sharing without login.
    """

    workspace_id = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
        db_index=True,
        help_text="Public ID used in URL; share this to collaborate.",
    )
    name = models.CharField(max_length=255, default="Untitled Graph")
    description = models.TextField(blank=True)
    # Graph data: list of node labels and list of [from, to, weight]
    nodes = models.JSONField(default=_default_nodes)  # e.g. ["A", "B", "C"]
    edges = models.JSONField(default=_default_edges)  # e.g. [["A", "B", 2], ["B", "C", 3]]
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "Graph Workspace"
        verbose_name_plural = "Graph Workspaces"

    def __str__(self) -> str:
        return f"{self.name} ({self.workspace_id})"

    def get_edges_as_tuples(self):
        """Return edges as list of (from, to, weight) for algorithm layer."""
        return [tuple(e) for e in self.edges]


class WorkspaceVersion(models.Model):
    """
    Snapshot of a workspace's graph state for version history and restore.
    """

    workspace = models.ForeignKey(
        GraphWorkspace,
        on_delete=models.CASCADE,
        related_name="versions",
    )
    snapshot = models.JSONField(
        help_text="Snapshot: {nodes: [...], edges: [[u,v,w], ...]}",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    comment = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Workspace Version"
        verbose_name_plural = "Workspace Versions"

    def __str__(self) -> str:
        return f"Version at {self.created_at}"
