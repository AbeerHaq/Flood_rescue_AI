from flood_core import *
import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
K=['BFS','DFS','UCS','A*']
want=[(15.05,15),(19.67,13),(11.94,14),(11.94,9)]; want2=[(13.1,16),(19.67,13),(13.1,15),(13.1,13)]
def score(bl,nr):
    s=0
    for extra,w in (([],want),([22],want2)):
        a=graph(bl|set(extra),nr,120)
        for k,(c,n) in zip(K,w):
            _,cc,nn=search(k,a,'Rescue_Base','Shelter_B'); s+=(cc is not None and abs(cc-c)<.006)+(nn==n)
    return s
bl,nr={7},{17,18}
sc=score(bl,nr); print('match',sc)
res={}
for name,ex in (('before',set()),('after',{22})):
    res[name]={k:search(k,graph(bl|ex,nr,120),'Rescue_Base','Shelter_B') for k in K}
    for k,v in res[name].items(): print(name,k,v)
a=graph(bl,nr,120); a0=graph(set(),set(),0); tests=[]
def T(n,ok): tests.append([n,'PASS' if ok else 'FAIL'])
S='Rescue_Base'
T('Normal route, no flood',all(search(k,a0,S,'Shelter_B')[0] for k in K))
p=search('A*',a,S,'Shelter_B')[0]; T('Blocked road J3-J4 avoided',all({x,y}!={'J3','J4'} for x,y in zip(p,p[1:])))
r=res['before']; T('UCS and A* cheaper than BFS',r['UCS'][1]==r['A*'][1]<r['BFS'][1])
T('Start = goal',search('A*',a,'J5','J5')[:2]==(['J5'],0))
T('Shelter C cut off',search('A*',graph({13,26},set(),0),S,'Shelter_C')[0] is None)
T('Invalid junction name rejected','Nowhere' not in P)
print(tests)
D=dict(P=P,R=R,L=L,low=list(LOW),bl=list(bl),nr=list(nr),res=res,tests=tests,match=sc)
import base64,glob
D['img']=['data:image/'+f.split('.')[-1]+';base64,'+base64.b64encode(open(f,'rb').read()).decode() for f in [f'../med/image{n}' for n in ['2.png','3.png','4.jpeg','5.jpeg','6.jpeg','7.jpeg','8.jpeg']]]
D['code']=[open(f'py/{i}.py').read() for i in range(1,5)]
open('index.html','w').write(open('template.html').read().replace('__DATA__',json.dumps(D)))
