# Настоящий Пхукет → geo.json для mapgen: дороги OSM, высоты, вода, плотность застройки. Данные © OpenStreetMap (ODbL), рельеф — Terrain Tiles
import json, math, numpy as np, sys, re
from scipy import ndimage as nd; from skimage.morphology import skeletonize, disk; from skimage.draw import line, polygon; from skimage.graph import route_through_array
SC=64; LA,LO=7.97,98.34
ll=lambda la,lo:((lo-LO)*110.25*SC,-(la-LA)*110.57*SC)
RG=[np.array([ll(b,a) for a,b in g]) for g in json.load(open("coast_rings.json"))]; P=RG[0]
X0,X1=int(P[:,0].min()-150),1000; Z0,Z1=int(P[:,1].min()-150),1790; W,H=X1-X0,Z1-Z0
load=lambda n:json.load(open(f"raw/{n}.json",encoding="utf8"))["elements"]
geom=lambda e:np.array([ll(p["lat"],p["lon"]) for p in e["geometry"]])-[X0,Z0]
def draw(M,g,v=1):
  for a,b in zip(g[:-1],g[1:]):
    if min(a[0],b[0])<1 or min(a[1],b[1])<1 or max(a[0],b[0])>W-2 or max(a[1],b[1])>H-2: continue
    r,c=line(int(a[1]),int(a[0]),int(b[1]),int(b[0])); M[r,c]=v
land=np.zeros((H,W),bool); main=np.zeros((H,W),bool)
for i,g in enumerate(RG):
  if g[:,0].min()<X0+40 or g[:,0].max()>X1-40 or g[:,1].max()>Z1-40 or g[:,1].min()<Z0+40: print("вне карты",len(g)); continue
  if len(g)<20 and i: pass
  r,c=polygon(g[:,1]-Z0,g[:,0]-X0,land.shape); land[r,c]=1
  if not i: main[r,c]=1
on=nd.binary_dilation(main,iterations=5)|(land&(np.arange(H)[:,None]+Z0>330)&(np.arange(W)[None]+X0>540))
ok=lambda e:(lambda g:np.mean([0<=p[0]<W and 0<=p[1]<H and on[int(p[1]),int(p[0])] for p in g])>.75)(geom(e))
roads=[e for e in load("roads") if ok(e)]; small=[e for e in load("small") if ok(e)]
# застройка: сколько улиц вокруг
S=np.zeros((H,W),np.float32)
for e in small+roads: draw(S,geom(e))
U=nd.gaussian_filter(S,11); U=np.clip(U/np.percentile(U[land&(U>.02)],97),0,1)
# сеть: главные дороги + третьестепенные + длинные улицы плотных районов
M=np.zeros((H,W),bool); K=np.full((H,W),-1,np.int32); ways=[]
def add(e,cls):
  g=geom(e); draw(M,g); ways.append((cls,(e.get("tags")or{}).get("name:en") or (e.get("tags")or{}).get("name") or "",(e.get("tags")or{}).get("ref",""))); draw(K,g,len(ways)-1)
for e in sorted(roads,key=lambda e:-{"primary":3,"secondary":2,"tertiary":1}.get(e["tags"]["highway"],0)):
  h=e["tags"]["highway"]; add(e,"H" if h=="primary" else "R" if h=="secondary" else "t")
D=nd.distance_transform_edt(~M); L=lambda g:np.hypot(*(np.diff(g,axis=0)).T).sum()
cand=[(L(geom(e)),e) for e in small]; cand=[c for c in cand if c[0]>16]; cand.sort(key=lambda c:-c[0]); n=0
for l,e in cand:
  g=geom(e); m=g[len(g)//2]; q=lambda A:np.array([A[int(min(max(p[1],0),H-1)),int(min(max(p[0],0),W-1))] for p in g])
  u=q(U).mean(); d=q(D)
  if u>.5 and np.median(d)>15 or u<=.5 and l>62 and np.median(d)>42:
    if d.min()>3 and l<60: continue
    add(e,"t" if u>.5 else "s"); x0,y0=np.maximum(g.min(0).astype(int)-90,0); x1,y1=g.max(0).astype(int)+90; D[y0:y1,x0:x1]=np.minimum(D[y0:y1,x0:x1],nd.distance_transform_edt(~M[y0:y1,x0:x1])); n+=1
print("улиц добавлено",n)
R=9; C=nd.distance_transform_edt(~M)<=R; lab,k=nd.label(~C); sz=np.bincount(lab.ravel()); C|=(sz[lab]<330)&(lab>0)
sk=skeletonize(C); near=nd.distance_transform_edt(~M,return_distances=False,return_indices=True)
# граф
nb=nd.convolve(sk.astype(int),np.ones((3,3),int),mode="constant")-1
J=sk&((nb>2)); jl,jn=nd.label(J,np.ones((3,3))); seg=sk&~J; sl,sn=nd.label(seg,np.ones((3,3))); node={}
cm=nd.center_of_mass(J,jl,range(1,jn+1)); N=[(c[1],c[0]) for c in cm]; E=[]
objs=nd.find_objects(sl)
for i in range(1,sn+1):
  o=objs[i-1]; ys,xs=np.nonzero(sl[o]==i); px=set(zip((xs+o[1].start).tolist(),(ys+o[0].start).tolist()))
  nn=lambda p:[(p[0]+a,p[1]+b) for a in(-1,0,1) for b in(-1,0,1) if (a or b) and (p[0]+a,p[1]+b) in px]
  ends=[p for p in px if len(nn(p))<=1] or [next(iter(px))]; cur=ends[0]; path=[cur]; px.discard(cur)
  while True:
    t=nn(cur)
    if not t: break
    t.sort(key=lambda q:abs(q[0]-cur[0])+abs(q[1]-cur[1])); cur=t[0]; path.append(cur); px.discard(cur)
  def nodeat(p):
    y,x=p[1],p[0]; w=jl[max(0,y-1):y+2,max(0,x-1):x+2]; w=w[w>0]; return int(w[0])-1 if len(w) else None
  a,b=nodeat(path[0]),nodeat(path[-1])
  if len(path)==1 or a==b and len(path)<20:
    if len(path)>1 or a is None: continue
    y,x=path[0][1],path[0][0]; w=jl[max(0,y-1):y+2,max(0,x-1):x+2]; w=sorted(set(w[w>0].tolist()))
    if len(w)<2: continue
    a,b=w[0]-1,w[1]-1
  for q,s in((a,0),(b,1)):
    pass
  if a is None: N.append(path[0]); a=len(N)-1
  if b is None: N.append(path[-1]); b=len(N)-1
  E.append([a,b,[N[a]]+path+[N[b]]])
plen=lambda p:sum(math.dist(p[i],p[i-1]) for i in range(1,len(p)))
# склеить узлы, что стоят вплотную
for lim in (6,11):
  for e in sorted(E,key=lambda e:plen(e[2])):
    if e[0]!=e[1] and plen(e[2])<lim:
      a,b=e[0],e[1]; deg=sum((f[0]==b)+(f[1]==b) for f in E); dga=sum((f[0]==a)+(f[1]==a) for f in E)
      if deg==1 or dga==1: continue
      N[a]=((N[a][0]+N[b][0])/2,(N[a][1]+N[b][1])/2); e[2]=None
      for f in E:
        if f[0]==b:f[0]=a
        if f[1]==b:f[1]=a
      E=[f for f in E if f[2] is not None]
def prune(lim):
  global E
  for _ in range(3):
    dg=[0]*len(N)
    for f in E: dg[f[0]]+=1; dg[f[1]]+=1
    E=[f for f in E if not(plen(f[2])<lim and (dg[f[0]]==1 or dg[f[1]]==1)) and not (f[0]==f[1] and plen(f[2])<70)]
def cls(p):
  c={}; nm={}
  for x,y in p[::3]:
    y,x=min(H-1,int(y)),min(W-1,int(x)); iy,ix=near[0][y,x],near[1][y,x]; k=K[iy,ix]
    if k<0: continue
    w=ways[k]; c[w[0]]=c.get(w[0],0)+{"H":2.5,"R":1.6,"t":1,"s":1}[w[0]]; 
    if w[1]: nm[w[1]]=nm.get(w[1],0)+1
  return max(c,key=c.get) if c else "t", max(nm,key=nm.get) if nm else ""
prune(26)
# склейка проходных узлов в длинные дороги
def join():
  global E
  E=[f+list(cls(f[2])) if len(f)==3 else f for f in E]; ch=1
  while ch:
    ch=0; at={}
    for f in E: at.setdefault(f[0],[]).append(f); at.setdefault(f[1],[]).append(f)
    for n,L in at.items():
      best=None
      for i in range(len(L)):
        for j in range(i):
          f,g=L[i],L[j]
          if f is g or f[0]==f[1] or g[0]==g[1]: continue
          if len(L)>2 and f[3]!=g[3]: continue
          pf=f[2] if f[1]==n else f[2][::-1]; pg=g[2] if g[0]==n else g[2][::-1]; a=pf[max(0,len(pf)-14)]; b=pg[min(len(pg)-1,13)]; o=N[n]; v1=(o[0]-a[0],o[1]-a[1]); v2=(b[0]-o[0],b[1]-o[1]); cs=(v1[0]*v2[0]+v1[1]*v2[1])/((math.hypot(*v1)*math.hypot(*v2)) or 1)
          if len(L)==2: cs+=2
          if cs>.8 and (best is None or cs>best[0]): best=(cs,f,g,pf,pg)
      if best:
        _,f,g,pf,pg=best; a=f[0] if f[1]==n else f[1]; b=g[1] if g[0]==n else g[0]
        big=f if plen(f[2])>=plen(g[2]) else g; rank="HRts"; c=min(f[3],g[3],key=rank.index) if len(L)==2 else f[3]
        E=[h for h in E if h is not f and h is not g]; E.append([a,b,pf+[o for o in [N[n]]]+pg,c,big[4]]); ch=1; break
# оставить связную сеть
def comp():
  par=list(range(len(N)))
  def f(a):
    while par[a]!=a: a=par[a]
    return a
  for e in E: par[f(e[0])]=f(e[1])
  L={}
  for e in E: L[f(e[0])]=L.get(f(e[0]),0)+plen(e[2])
  b=max(L,key=L.get); print("связная",round(L[b]),"отброшено",[round(v) for k,v in L.items() if k!=b]); return [e for e in E if f(e[0])==b]
E=comp(); join()
print("узлов",len(N),"дорог",len(E),"длина",round(sum(plen(f[2]) for f in E)))
def soft(p,n):
  p=np.array(p,float)
  for _ in range(n): p[1:-1]=(p[:-2]+2*p[1:-1]+p[2:])/4
  return p
def res(p,st):
  d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; k=max(2,int(round(d[-1]/st))+1); t=np.linspace(0,d[-1],k); return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
out=[]; WD={"H":5.6,"R":4.4,"t":3.9,"s":3.3}
for a,b,p,c,nm in E:
  q=res(soft(p,14),4)
  if len(q)<5: continue
  u=np.mean([U[min(H-1,int(y)),min(W-1,int(x))] for x,y in q]); cc=c if c in"HR" else "T" if u>.42 else ("S" if c=="s" else "R")
  out.append({"c":cc,"w":WD[c],"n":nm,"p":[[round(x+X0,2),round(y+Z0,2)] for x,y in q]})
# высоты
z=12; n2=2**z; A=np.load("dem.npy"); tx0,ty0=3165*256,1953*256
xx=np.arange(X0,X1,4); zz=np.arange(Z0,Z1,4); lon=xx/(110.25*SC)+LO; lat=-zz/(110.57*SC)+LA
px=(lon+180)/360*n2*256-tx0; py=(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n2*256-ty0
Ds=nd.gaussian_filter(np.maximum(A,0),2.0); dem=nd.map_coordinates(Ds,np.meshgrid(py,px,indexing="ij"),order=1,mode="nearest")
dem.astype("<f4").tofile("dem.f32"); 
u8=(nd.zoom(U,1/8,order=1)*255).clip(0,255) ; ug=np.arange(0,H,8),np.arange(0,W,8); u8=(U[np.ix_(*ug)]*255).astype(np.uint8); u8.tofile("urb.u8")
WT=np.zeros((H,W),np.float32); lakes=[]
def area(g): return abs(np.sum(g[:-1,0]*g[1:,1]-g[1:,0]*g[:-1,1]))/2
for e in load("water"):
  g=geom(e); t=e["tags"]; a=area(g)
  if t.get("natural")=="wetland": r,c=polygon(g[:,1],g[:,0],WT.shape); WT[r,c]=1
  elif a>330: lakes.append({"n":t.get("name:en",t.get("name","")),"a":round(a),"p":[[round(x+X0,1),round(y+Z0,1)] for x,y in g]})
wg=(nd.gaussian_filter(WT,5)[np.ix_(*ug)]*255).astype(np.uint8); wg.tofile("wet.u8")
sev=[]
for e in load("poi"):
  t=e["tags"]; c=e.get("center",e); nm=(t.get("name:en") or t["name"]).lower()
  if re.match("7.?(-|e)",nm) and t.get("shop"): x,y=ll(c["lat"],c["lon"]); sev.append([round(x),round(y)])
# берег: расстояние до воды в шагах, озёра — тоже вода
lk=np.zeros((H,W),bool)
for l in lakes: g=np.array(l["p"])-[X0,Z0]; r,c=polygon(g[:,1],g[:,0],lk.shape); lk[r,c]=1
lk=nd.binary_opening(lk,disk(3)); rm=np.zeros((H,W),bool)
for o in out: draw(rm,np.array(o["p"])-[X0,Z0])
dr=nd.distance_transform_edt(~rm); l2=(land&~(lk&(dr>12)))|(dr<11); l2=nd.binary_opening(l2,disk(2)); l2=~nd.binary_opening(~l2,disk(3))
sd=nd.distance_transform_edt(l2)-nd.distance_transform_edt(~l2); sd=nd.gaussian_filter(sd,1.6); sg=sd[np.ix_(np.arange(0,H,6),np.arange(0,W,6))].astype("<f4"); sg.tofile("sh.f32")
json.dump({"x1":X1,"z1":Z1,"sh":[sg.shape[1],sg.shape[0],6],"x0":X0,"z0":Z0,"dem":[len(xx),len(zz),4],"urb":[u8.shape[1],u8.shape[0],8],"paths":out,"lakes":lakes,"seven":sev},open("geo.json","w",encoding="utf8"),ensure_ascii=False)
print("дорог",len(out),"озёр",len(lakes),"7-11",len(sev))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
f,ax=plt.subplots(1,2,figsize=(20,22)); 
for k in(0,1):
  ax[k].imshow(dem if k==0 else np.where(l2,1.,0),extent=[X0,X1,Z1,Z0],cmap="Greens" if k else "terrain",vmax=2 if k else 520)
  if k==1:
    for o in out: p=np.array(o["p"]); ax[k].plot(p[:,0],p[:,1],lw={"H":3,"R":2,"T":1.2,"S":1}[o["c"]],c={"H":"r","R":"b","T":"k","S":"brown"}[o["c"]])
plt.tight_layout(); plt.savefig("net.png",dpi=70)
