import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL","")
F="abcdefgh"
N=[[-1]*4 for _ in range(32)]
J=[[0]*4 for _ in range(32)]
NM=[""]*32
for s in range(32):
 r,f=s//4,2*(s%4)+(s//4&1)
 NM[s]=F[f]+str(r+1)
 for d,(a,b) in enumerate(((1,1),(1,-1),(-1,1),(-1,-1))):
  x,y=r+a,f+b
  if 0<=x<8 and 0<=y<8:
   t=x*4+(y-(x&1))//2;N[s][d]=t
   x2,y2=r+2*a,f+2*b
   if 0<=x2<8 and 0<=y2<8:J[s][d]=(x2*4+(y2-(x2&1))//2,t)
PM=[0]*32;PK=[0]*32
for s in range(32):
 r,f=s//4,2*(s%4)+(s//4&1)
 c=3-abs(f-3.5)
 PM[s]=100+6*r+2*int(c)+(8 if r==0 else 0)
 PK[s]=195+2*int(c)+2*int(3-abs(r-3.5))
DR=((0,1),(0,1,2,3),(2,3),(0,1,2,3))
TT={}
ND=0
LIM=20000
class B(Exception):pass
def jp(b,s,p,path,taken,acc,sd):
 any=False
 f0=3 if sd==0 else 1
 for d in DR[p-1]:
  j=J[s][d]
  if j and f0<=b[j[1]]<=f0+1 and not b[j[0]]:
   r=j[0]//4
   if p&1 and ((sd==0 and r==7) or (sd==1 and r==0)):
    acc.append((-(len(taken)+1),path+(j[0],),taken+(j[1],)));any=True;continue
   nb=bytearray(b);nb[s]=0;nb[j[1]]=0;nb[j[0]]=p
   jp(bytes(nb),j[0],p,path+(j[0],),taken+(j[1],),acc,sd);any=True
 if not any and len(path)>1:acc.append((-len(taken),path,taken))
def gen(b,sd):
 cp=[];st=[]
 f0=3 if sd==0 else 1
 for s,p in enumerate(b):
  if not p or (sd==0 and p>2) or (sd==1 and p<3):continue
  hj=False
  for d in DR[p-1]:
   t=N[s][d]
   if t>=0 and not b[t]:st.append((0,(s,t),()))
   j=J[s][d]
   if j and f0<=b[j[1]]<=f0+1 and not b[j[0]]:hj=True
  if hj:jp(b,s,p,(s,),(),cp,sd)
 return (cp,()) if cp else ((),st)
def app(b,m,sd):
 nb=bytearray(b);p=nb[m[1][0]];nb[m[1][0]]=0
 for c in m[2]:nb[c]=0
 e=m[1][-1]
 if p&1 and ((sd==0 and e//4==7) or (sd==1 and e//4==0)):p+=1
 nb[e]=p;return bytes(nb)
def ev(b,sd,PM=PM,PK=PK):
 v=n=bk=wk=0
 for s,p in enumerate(b):
  if p==1:v+=PM[s];n+=1
  elif p==2:v+=PK[s];n+=1;bk+=1
  elif p==3:v-=PM[31-s];n+=1
  elif p==4:v-=PK[31-s];n+=1;wk+=1
 if n<11:v+=(bk-wk)*(11-n)*3
 return v if sd==0 else -v
def srch(b,sd,dp,a,be,pl):
 global ND;ND+=1
 if ND>LIM:raise B
 k=(b,sd);e=TT.get(k);a0=a
 if e and e[0]>=dp:
  f=e[2]
  if f==0:return e[1]
  if f==1:a=max(a,e[1])
  else:be=min(be,e[1])
  if a>=be:return e[1]
 cp,st=gen(b,sd)
 if not cp and not st:return -9999+pl
 if dp<=0:
  v=ev(b,sd)
  if not cp:return v
  a=max(a,v)
  if a>=be:return a
 mv=cp or st
 if len(mv)>1:
  mv.sort()
  tm=e[3] if e else None
  if tm is not None and tm in mv:mv.remove(tm);mv.insert(0,tm)
 bs=None;bv=-10**9
 for m in mv:
  v=-srch(app(b,m,sd),1-sd,dp-1,-be,-a,pl+1)
  if v>bv:bv=v;bs=m
  if v>a:a=v
  if a>=be:break
 TT[k]=(dp,bv,0 if bv>a0 and bv<be else 1 if bv>=be else 2,bs)
 return bv
def best(b,sd):
 global ND,LIM;ND=0
 n=sum(1 for p in b if p)
 LIM=40000 if n<13 else 20000
 cp,st=gen(b,sd)
 mv=cp or st
 if len(mv)==1:return mv[0]
 mv.sort()
 bm=mv[0]
 for d in range(2,12 if n<13 else 10):
  try:
   sc={}
   a=-10**9
   for m in mv:
    v=-srch(app(b,m,sd),1-sd,d-1,-10**9,-a,1)
    sc[m]=v
    if v>a:a=v
   mv.sort(key=lambda m:-sc[m]);bm=mv[0]
  except B:break
 return bm
def post(p,body):
 req=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(req) as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code} {e.read().decode(errors='replace')}")
def bdof(pos):
 q=pos.split()
 return bytes(".bBwW".index(c) for c in q[0]),(0 if q[1]=="b" else 1)
def mstr(m):return "".join(NM[s] for s in m[1])
if __name__=="__main__":
 if not U:sys.exit("MAKEFUN_ENV_URL is not set")
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   b,sd=bdof(g["position"])
   ms=mstr(best(b,sd))
   if ms not in g["legal_moves"]:ms=g["legal_moves"][0]
   g=post("/move",{"game":g["game"],"move":ms})
  print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
