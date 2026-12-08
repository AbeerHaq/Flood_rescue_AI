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
