"""
Views for Graph Workspace: create, load by ID, edit, version history, restore.
No authentication.
"""

import json
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpRequest, HttpResponse

from graphs.models import GraphWorkspace, WorkspaceVersion
from graphs.forms import GraphDataForm, WorkspaceForm
from graphs.services import WorkspaceService
from algorithms.services import MSTService
from algorithms.services.mst_service import MSTValidationError


def index(request: HttpRequest) -> HttpResponse:
    """Landing: list recent workspaces and create new workspace."""
    workspaces = GraphWorkspace.objects.all()[:20]
    return render(request, "graphs/index.html", {"workspaces": workspaces})


def workspace_create(request: HttpRequest) -> HttpResponse:
    """Create a new workspace and redirect to its URL."""
    if request.method == "POST":
        form = WorkspaceForm(request.POST)
        if form.is_valid():
            ws = form.save()
            return redirect("graphs:workspace_detail", workspace_id=str(ws.workspace_id))
    else:
        form = WorkspaceForm(initial={"name": "Untitled Graph"})
    return render(request, "graphs/workspace_form.html", {"form": form})


def workspace_detail(
    request: HttpRequest,
    workspace_id: str,
) -> HttpResponse:
    """Load workspace by unique ID; show editor and run MST."""
    workspace = get_object_or_404(GraphWorkspace, workspace_id=workspace_id)
    versions = workspace.versions.all()[:15]
    # Build graph_data for frontend (nodes, edges, and optionally last MST result)
    graph_data = {
        "nodes": workspace.nodes,
        "edges": workspace.edges,
        "workspace_id": str(workspace.workspace_id),
        "name": workspace.name,
        "description": workspace.description,
    }
    comparison = None
    if workspace.nodes and workspace.edges:
        try:
            edges_tuples = workspace.get_edges_as_tuples()
            comparison = MSTService.run_comparison(workspace.nodes, edges_tuples)
            graph_data["prim"] = [[e["from"], e["to"], e["weight"]] for e in comparison.prim.edges]
            graph_data["kruskal"] = [[e["from"], e["to"], e["weight"]] for e in comparison.kruskal.edges]
            graph_data["prim_cost"] = comparison.prim.total_weight
            graph_data["kruskal_cost"] = comparison.kruskal.total_weight
            graph_data["prim_time"] = comparison.prim.execution_time_seconds
            graph_data["kruskal_time"] = comparison.kruskal.execution_time_seconds
        except MSTValidationError:
            pass
    edges_text = "\n".join(
        " ".join(str(x) for x in e) for e in workspace.edges
    )
    return render(
        request,
        "graphs/workspace.html",
        {
            "workspace": workspace,
            "versions": versions,
            "graph_data_json": json.dumps(graph_data),
            "edges_text": edges_text,
        },
    )


@require_http_methods(["POST"])
def workspace_update_graph(request: HttpRequest, workspace_id: str) -> JsonResponse:
    """Update workspace nodes/edges (auto-save). Expects JSON body: {nodes: [], edges: [[u,v,w], ...]}."""
    workspace = get_object_or_404(GraphWorkspace, workspace_id=workspace_id)
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    nodes = data.get("nodes", [])
    edges = data.get("edges", [])
    if not isinstance(nodes, list) or not isinstance(edges, list):
        return JsonResponse({"error": "nodes and edges must be arrays"}, status=400)
    # Normalize edges to list of lists
    normalized_edges = []
    for e in edges:
        if isinstance(e, (list, tuple)) and len(e) == 3:
            u, v, w = e[0], e[1], e[2]
            try:
                w = int(w) if isinstance(w, (int, float)) and w == int(w) else float(w)
            except (TypeError, ValueError):
                w = 0
            normalized_edges.append([str(u), str(v), w])
    workspace.nodes = [str(n) for n in nodes]
    workspace.edges = normalized_edges
    workspace.save()
    # Optionally save version on each save (or throttle in frontend)
    WorkspaceService.save_version(workspace, comment="Auto-save")
    return JsonResponse({"ok": True, "updated_at": workspace.updated_at.isoformat()})


@require_http_methods(["POST"])
def workspace_restore_version(request: HttpRequest, workspace_id: str, version_pk: int) -> JsonResponse:
    """Restore workspace to a previous version."""
    workspace = get_object_or_404(GraphWorkspace, workspace_id=workspace_id)
    version = get_object_or_404(WorkspaceVersion, pk=version_pk, workspace=workspace)
    WorkspaceService.restore_version(workspace, version)
    return JsonResponse({"ok": True, "restored": version_pk})


def workspace_run_mst(request: HttpRequest, workspace_id: str) -> JsonResponse:
    """Run both MST algorithms for the workspace graph; return JSON (for API and AJAX)."""
    workspace = get_object_or_404(GraphWorkspace, workspace_id=workspace_id)
    edges_tuples = workspace.get_edges_as_tuples()
    try:
        comparison = MSTService.run_comparison(workspace.nodes, edges_tuples)
        return JsonResponse(comparison.to_dict())
    except MSTValidationError as e:
        return JsonResponse({"error": e.message, "details": e.details}, status=400)
