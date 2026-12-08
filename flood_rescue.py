import heapq, time, math
from collections import deque

JUNCTIONS = {
    'Rescue_Base': (33.640, 73.000), 'J1': (33.640, 73.020), 'J2': (33.640, 73.040),
    'J3': (33.655, 73.010), 'J4': (33.655, 73.030), 'J5': (33.655, 73.050),
    'J6': (33.670, 73.000), 'J7': (33.670, 73.020), 'J8': (33.670, 73.040),
    'J9': (33.685, 73.015), 'J10': (33.685, 73.035), 'J11': (33.685, 73.055),
    'J12': (33.700, 73.060),
    'Shelter_A': (33.700, 73.010), 'Shelter_B': (33.700, 73.040), 'Shelter_C': (33.660, 73.065),
}
ROADS = [
    ('Rescue_Base','J1',False), ('Rescue_Base','J3',False), ('J1','J2',False), ('J1','J3',False),
    ('J1','J4',True),  ('J2','J4',False), ('J2','J5',False), ('J3','J4',True),  ('J3','J6',False),
    ('J3','J7',False), ('J4','J7',True),  ('J4','J8',False), ('J5','J8',False), ('J5','Shelter_C',False),
    ('J6','J7',False), ('J6','J9',False), ('J7','J9',True),  ('J7','J10',False),('J8','J10',False),
    ('J8','J11',False),('J9','Shelter_A',False), ('J9','J10',False), ('J10','Shelter_B',False),
    ('J10','J11',False),('J11','J12',False), ('J12','Shelter_B',False), ('J11','Shelter_C',False),
    ('Shelter_A','Shelter_B',False),
]
def edge(u, v):
    return frozenset((u, v))
def haversine(a, b):
    (lat1, lon1), (lat2, lon2) = JUNCTIONS[a], JUNCTIONS[b]
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    h = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 6371.0 * 2 * math.asin(math.sqrt(h))
ROAD_LENGTH = {edge(u, v): round(haversine(u, v) * 1.25, 2) for u, v, _ in ROADS}
LOW_LYING = {edge(u, v) for u, v, low in ROADS if low}
print(f"{len(JUNCTIONS)} junctions, {len(ROADS)} roads")
WATER_LIMIT = 0.5
RAIN_LIMIT = 100
RULES = [
    {'id':'R1', 'if':{'water_above_limit':True}, 'then':'road_blocked'},
    {'id':'R2', 'if':{'near_flood_area':True, 'road_blocked':False}, 'then':'risk_high'},
    {'id':'R3', 'if':{'low_lying':True, 'rainfall_high':True, 'road_blocked':False, 'risk_high':False}, 'then':'risk_caution'},
]
def new_scenario(rainfall=0, water=None, near_flood=()):
    return {'rainfall': rainfall,
            'water': {edge(*e): w for e, w in (water or {}).items()},
            'near_flood': {edge(*e) for e in near_flood}}
def road_facts(u, v, scn):
    e = edge(u, v)
    return {'water_above_limit': scn['water'].get(e, 0) > WATER_LIMIT,
            'near_flood_area': e in scn['near_flood'],
            'low_lying': e in LOW_LYING,
            'rainfall_high': scn['rainfall'] > RAIN_LIMIT}
def forward_chain(facts):
    facts, fired = dict(facts), []
    changed = True
    while changed:
        changed = False
        for r in RULES:
            if all(facts.get(f, False) == val for f, val in r['if'].items()) and not facts.get(r['then'], False):
                facts[r['then']] = True
                fired.append(r['id'])
                changed = True
    return facts, fired
def backward_chain(goal, facts):
    if goal in facts:
        return facts[goal]
    return any(all(backward_chain(s, facts) == need for s, need in r['if'].items())
               for r in RULES if r['then'] == goal)
def build_graph(scn):
    adj = {n: [] for n in JUNCTIONS}
    for u, v, _ in ROADS:
        facts, _ = forward_chain(road_facts(u, v, scn))
        if facts.get('road_blocked'):
            continue
        mult = 3 if facts.get('risk_high') else 2 if facts.get('risk_caution') else 1
        cost = round(ROAD_LENGTH[edge(u, v)] * mult, 3)
        adj[u].append((v, cost)); adj[v].append((u, cost))
    return adj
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
START, GOAL = 'Rescue_Base', 'Shelter_B'   # sir can change the goal here
FLOOD = new_scenario(rainfall=120, water={('J3','J4'): 1.0},
                     near_flood=[('J7','J10'), ('J8','J10')])

def plan_route(start, goal, scn):
    if start not in JUNCTIONS or goal not in JUNCTIONS:
        return None, "ERROR: unknown junction"
    adj = build_graph(scn)
    res = {name: fn(adj, start, goal) for name, fn in ALGORITHMS.items()}
    if not res['A*']['path']:                      # rule R4
        return None, "no safe route available"
    return res, "ok"

def show(title, scn):
    print("\n" + title)
    res, msg = plan_route(START, GOAL, scn)
    if not res: return print(msg)
    for name, r in res.items():
        print(f"{name:4} cost={r['cost']:<7} expanded={r['expanded']:<3} {' > '.join(r['path'])}")

show("BEFORE new flood", FLOOD)
FLOOD2 = new_scenario(rainfall=120, water={('J3','J4'): 1.0, ('J10','Shelter_B'): 1.0},
                      near_flood=[('J7','J10'), ('J8','J10')])
show("AFTER new flood on J10 - Shelter_B", FLOOD2)
print("\nBackward chaining, is J1-J4 caution?", backward_chain('risk_caution', road_facts('J1','J4',FLOOD)))
