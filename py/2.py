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
