from django.shortcuts import render
from .algorithms import prims_algorithm, kruskal_algorithm
import json

def index(request):
    result = None
    graph_json = None

    if request.method == "POST":
        vertices = request.POST.get("vertices").split(",")

        edges_input = request.POST.get("edges").strip().split("\n")
        edges = []

        graph = {v: [] for v in vertices}

        for line in edges_input:
            u, v, w = line.split()
            w = int(w)

            edges.append((u, v, w))
            graph[u].append((v, w))
            graph[v].append((u, w))

        prim_mst, prim_cost = prims_algorithm(graph, vertices[0])
        kruskal_mst, kruskal_cost = kruskal_algorithm(edges, vertices)

        graph_json = json.dumps({
            "nodes": vertices,
            "edges": edges,
            "prim": prim_mst,
            "kruskal": kruskal_mst
            })


        result = {
            "prim": prim_mst,
            "prim_cost": prim_cost,
            "kruskal": kruskal_mst,
            "kruskal_cost": kruskal_cost
        }

    return render(request, "index.html", {
        "result": result,
        "graph_data": graph_json
    })
