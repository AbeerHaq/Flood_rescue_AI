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
