def _result(path, adj, expanded):
    cost = None
    if path:
        w = {(a, b): c for a in adj for b, c in adj[a]}
        cost = round(sum(w[(a, b)] for a, b in zip(path, path[1:])), 3)
    return {'path': path, 'cost': cost, 'expanded': expanded}

def bfs(adj, start, goal):
    expanded, queue, seen = 0, deque([[start]]), {start}
    while queue:
        path = queue.popleft(); node = path[-1]; expanded += 1
        if node == goal: return _result(path, adj, expanded)
        for nxt, _ in adj[node]:
            if nxt not in seen:
                seen.add(nxt); queue.append(path + [nxt])
    return _result(None, adj, expanded)

def dfs(adj, start, goal):
    expanded, stack, seen = 0, [[start]], set()
    while stack:
        path = stack.pop(); node = path[-1]
        if node in seen: continue
        seen.add(node); expanded += 1
        if node == goal: return _result(path, adj, expanded)
        for nxt, _ in adj[node]:
            if nxt not in seen: stack.append(path + [nxt])
    return _result(None, adj, expanded)

def best_first(adj, start, goal, h):
    expanded, heap, best = 0, [(h(start), 0, start, [start])], {}
    while heap:
        f, g, node, path = heapq.heappop(heap)
        if node in best and best[node] <= g: continue
        best[node] = g; expanded += 1
        if node == goal: return _result(path, adj, expanded)
        for nxt, c in adj[node]:
            heapq.heappush(heap, (g + c + h(nxt), g + c, nxt, path + [nxt]))
    return _result(None, adj, expanded)

def ucs(adj, start, goal):
    return best_first(adj, start, goal, lambda n: 0)

def astar(adj, start, goal):
    return best_first(adj, start, goal, lambda n: haversine(n, goal))

ALGORITHMS = {'BFS': bfs, 'DFS': dfs, 'UCS': ucs, 'A*': astar}
