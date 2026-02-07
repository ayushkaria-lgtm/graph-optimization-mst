"""
REST API views: workspaces CRUD, submit graph, run MST.
No authentication.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from graphs.models import GraphWorkspace
from algorithms.services import MSTService
from algorithms.services.mst_service import MSTValidationError

from .serializers import (
    GraphWorkspaceSerializer,
    GraphWorkspaceListSerializer,
    GraphPayloadSerializer,
)


class GraphWorkspaceViewSet(viewsets.ModelViewSet):
    """
    CRUD for workspaces.
    list: GET /api/workspaces/
    create: POST /api/workspaces/
    retrieve: GET /api/workspaces/<workspace_id>/
    update: PUT /api/workspaces/<workspace_id>/
    partial_update: PATCH /api/workspaces/<workspace_id>/
    destroy: DELETE /api/workspaces/<workspace_id>/
    """

    queryset = GraphWorkspace.objects.all()
    lookup_field = "workspace_id"
    lookup_url_kwarg = "workspace_id"

    def get_serializer_class(self):
        if self.action == "list":
            return GraphWorkspaceListSerializer
        return GraphWorkspaceSerializer

    @action(detail=True, methods=["post"], url_path="graph")
    def update_graph(self, request, workspace_id=None):
        """Submit graph data for this workspace. Body: { nodes: [], edges: [[u,v,w], ...] }."""
        workspace = self.get_object()
        ser = GraphPayloadSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        workspace.nodes = ser.validated_data["nodes"]
        workspace.edges = [
            [e[0], e[1], e[2]]
            for e in ser.validated_data["edges"]
        ]
        workspace.save()
        return Response(
            GraphWorkspaceSerializer(workspace).data,
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["get", "post"], url_path="run-mst")
    def run_mst(self, request, workspace_id=None):
        """
        Run both MST algorithms on the workspace graph.
        Returns: { prim: {...}, kruskal: {...}, edges, vertices }
        """
        workspace = self.get_object()
        edges_tuples = workspace.get_edges_as_tuples()
        if not workspace.nodes and not edges_tuples:
            return Response(
                {"error": "Workspace has no graph data"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            comparison = MSTService.run_comparison(workspace.nodes, edges_tuples)
            return Response(comparison.to_dict())
        except MSTValidationError as e:
            return Response(
                {"error": e.message, "details": e.details},
                status=status.HTTP_400_BAD_REQUEST,
            )


class RunMSTAPIView(APIView):
    """
    POST /api/mst/run/
    Body: { "nodes": ["A","B","C"], "edges": [["A","B",2], ["B","C",3], ...] }
    Returns: { prim: { algorithm_name, edges, total_weight, execution_time_seconds }, kruskal: {...} }
    """

    def post(self, request):
        ser = GraphPayloadSerializer(data=request.data)
        if not ser.is_valid():
            return Response(ser.errors, status=status.HTTP_400_BAD_REQUEST)
        nodes = ser.validated_data["nodes"]
        edges_raw = ser.validated_data["edges"]
        edges_tuples = [(e[0], e[1], e[2]) for e in edges_raw]
        try:
            comparison = MSTService.run_comparison(nodes, edges_tuples)
            return Response(comparison.to_dict())
        except MSTValidationError as e:
            return Response(
                {"error": e.message, "details": e.details},
                status=status.HTTP_400_BAD_REQUEST,
            )
