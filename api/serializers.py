"""
REST API serializers with validation.
"""

from rest_framework import serializers
from graphs.models import GraphWorkspace, WorkspaceVersion


class WorkspaceVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkspaceVersion
        fields = ["id", "created_at", "comment", "snapshot"]


class GraphWorkspaceSerializer(serializers.ModelSerializer):
    versions = WorkspaceVersionSerializer(many=True, read_only=True)

    class Meta:
        model = GraphWorkspace
        fields = [
            "workspace_id",
            "name",
            "description",
            "nodes",
            "edges",
            "created_at",
            "updated_at",
            "versions",
        ]
        read_only_fields = ["workspace_id", "created_at", "updated_at"]


class GraphWorkspaceListSerializer(serializers.ModelSerializer):
    """Minimal for list view."""

    class Meta:
        model = GraphWorkspace
        fields = ["workspace_id", "name", "updated_at"]


class GraphPayloadSerializer(serializers.Serializer):
    """Validate graph data for submit/run MST."""

    nodes = serializers.ListField(
        child=serializers.CharField(),
        allow_empty=False,
        help_text="List of vertex labels",
    )
    edges = serializers.ListField(
        help_text="List of [from, to, weight]",
    )

    def validate_edges(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("edges must be a list")
        vertex_set = set(self.initial_data.get("nodes", []))
        for e in value:
            if not isinstance(e, (list, tuple)) or len(e) != 3:
                raise serializers.ValidationError("Each edge must be [from, to, weight]")
            u, v, w = e[0], e[1], e[2]
            if u not in vertex_set or v not in vertex_set:
                raise serializers.ValidationError(f"Edge references vertex not in nodes: {u}-{v}")
            try:
                w_num = float(w) if not isinstance(w, (int, float)) else w
                if w_num < 0:
                    raise serializers.ValidationError("Weight must be non-negative")
            except (TypeError, ValueError):
                raise serializers.ValidationError("Weight must be a number")
        return value


class RunMSTResponseSerializer(serializers.Serializer):
    """Structure of run-MST response (for documentation)."""

    algorithm_name = serializers.CharField()
    edges = serializers.ListField()
    total_weight = serializers.FloatField()
    execution_time_seconds = serializers.FloatField()
