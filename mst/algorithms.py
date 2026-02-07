import heapq

# ---------- Prim's ----------
def prims_algorithm(graph, start):
    visited = set()
    min_heap = [(0, start, None)]
    mst = []
    total_cost = 0

    while min_heap:
        cost, u, parent = heapq.heappop(min_heap)
        if u in visited:
            continue

        visited.add(u)
        total_cost += cost

        if parent is not None:
            mst.append((parent, u, cost))

        for v, w in graph[u]:
            if v not in visited:
                heapq.heappush(min_heap, (w, v, u))

    return mst, total_cost


# ---------- Kruskal's ----------
def kruskal_algorithm(edges, vertices):
    parent = {v: v for v in vertices}

    def find(v):
        if parent[v] != v:
            parent[v] = find(parent[v])
        return parent[v]

    def union(a, b):
        parent[find(a)] = find(b)

    mst = []
    total_cost = 0

    edges.sort(key=lambda x: x[2])

    for u, v, w in edges:
        if find(u) != find(v):
            union(u, v)
            mst.append((u, v, w))
            total_cost += w

    return mst, total_cost
