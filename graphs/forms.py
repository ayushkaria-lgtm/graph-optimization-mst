"""
Form validation for graph workspace and graph data.
"""

from django import forms
from django.core.exceptions import ValidationError

from graphs.models import GraphWorkspace


class GraphDataForm(forms.Form):
    """Validate vertices and edges input (textarea format)."""

    vertices = forms.CharField(
        required=True,
        strip=True,
        widget=forms.TextInput(attrs={"placeholder": "A,B,C,D"}),
    )
    edges = forms.CharField(
        required=True,
        strip=True,
        widget=forms.Textarea(attrs={"rows": 6, "placeholder": "A B 2\nB C 3\nA C 1"}),
    )

    def clean_vertices(self) -> list[str]:
        raw = self.cleaned_data.get("vertices", "")
        if not raw:
            raise ValidationError("At least one vertex is required.")
        parts = [p.strip() for p in raw.split(",") if p.strip()]
        if not parts:
            raise ValidationError("At least one vertex is required.")
        if len(parts) != len(set(parts)):
            raise ValidationError("Duplicate vertices are not allowed.")
        return parts

    def clean_edges(self) -> list[tuple[str, str, int | float]]:
        raw = self.cleaned_data.get("edges", "")
        vertices = self.cleaned_data.get("vertices")
        if vertices is None:
            return []
        vertex_set = set(vertices)
        result: list[tuple[str, str, int | float]] = []
        for line in raw.strip().splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 3:
                raise ValidationError(f"Each edge must be 'u v weight' (got: {line})")
            u, v, w_str = parts
            if u not in vertex_set or v not in vertex_set:
                raise ValidationError(f"Edge {u}-{v} references a vertex not in the vertex list.")
            try:
                w = int(w_str) if "." not in w_str else float(w_str)
            except ValueError:
                raise ValidationError(f"Edge weight must be a number: {w_str}")
            if w < 0:
                raise ValidationError(f"Edge weight must be non-negative: {w}")
            result.append((u, v, w))
        return result


class WorkspaceForm(forms.ModelForm):
    """Create/update workspace name and description."""

    class Meta:
        model = GraphWorkspace
        fields = ["name", "description"]
