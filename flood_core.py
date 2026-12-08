import heapq, math, random
from collections import deque
P={'Rescue_Base':(33.640,73.000),'J1':(33.640,73.020),'J2':(33.640,73.040),'J3':(33.655,73.010),'J4':(33.655,73.030),'J5':(33.655,73.050),'J6':(33.670,73.000),'J7':(33.670,73.020),'J8':(33.670,73.040),'J9':(33.685,73.015),'J10':(33.685,73.035),'J11':(33.685,73.055),'J12':(33.700,73.060),'Shelter_A':(33.700,73.010),'Shelter_B':(33.700,73.040),'Shelter_C':(33.660,73.065)}
R=[tuple(x.split(':')) for x in "Rescue_Base:J1 Rescue_Base:J3 J1:J2 J1:J3 J1:J4 J2:J4 J2:J5 J3:J4 J3:J6 J3:J7 J4:J7 J4:J8 J5:J8 J5:Shelter_C J6:J7 J6:J9 J7:J9 J7:J10 J8:J10 J8:J11 J9:Shelter_A J9:J10 J10:Shelter_B J10:J11 J11:J12 J12:Shelter_B J11:Shelter_C Shelter_A:Shelter_B".split()]
LOW={4,7,10,16}
def h(a,b):
    (x,y),(u,v)=P[a],P[b]; p,q=math.radians(x),math.radians(u)
    return 12742*math.asin(math.sqrt(math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(math.radians(v-y)/2)**2))
L=[round(h(a,b)*1.25,2) for a,b in R]
def graph(blocked,near,rain):
    adj={n:[] for n in P}
    for i,(a,b) in enumerate(R):
        if i in blocked: continue
        c=round(L[i]*(3 if i in near else 2 if i in LOW and rain>100 else 1),3)
        adj[a].append((b,c)); adj[b].append((a,c))
    return adj
def search(kind,adj,s,g):
    n=0; seen=set()
    if kind=='BFS':
        q=deque([(0,[s])]); seen={s}
        while q:
            c,p=q.popleft(); n+=1
            if p[-1]==g: return p,round(c,3),n
            for x,w in adj[p[-1]]:
                if x not in seen: seen.add(x); q.append((c+w,p+[x]))
    elif kind=='DFS':
        q=[(0,[s])]
        while q:
            c,p=q.pop()
            if p[-1] in seen: continue
            seen.add(p[-1]); n+=1
            if p[-1]==g: return p,round(c,3),n
            q+=[(c+w,p+[x]) for x,w in adj[p[-1]] if x not in seen]
    else:
        H=(lambda x:h(x,g)) if kind=='A*' else (lambda x:0)
        q=[(H(s),0,s,[s])]; best={}
        while q:
            _,c,u,p=heapq.heappop(q)
            if u in best and best[u]<=c: continue
            best[u]=c; n+=1
            if u==g: return p,round(c,3),n
            for x,w in adj[u]: heapq.heappush(q,(c+w+H(x),c+w,x,p+[x]))
    return None,None,n
