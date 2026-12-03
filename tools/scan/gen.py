# синтетические «фото» бумажной карты в рамке камеры 2:3
import os, sys, json, glob, random, math, numpy as np, cv2
cv2.setNumThreads(2)
DECK=r"C:\Users\ТИВИЩКА\Documents\DACHA печать"; APP=r"C:\Users\ТИВИЩКА\Documents\DACHA MAFIA"
def rd(p): return cv2.imdecode(np.fromfile(p,np.uint8),cv2.IMREAD_COLOR)
MM=400/25.4; o=round(3*MM); tw,th=round(70*MM),round(105*MM); CW,CH=360,540
def rounded(im,r=15):
    a=np.zeros(im.shape[:2],np.uint8); h,w=a.shape; cv2.rectangle(a,(r,0),(w-r,h),255,-1); cv2.rectangle(a,(0,r),(w,h-r),255,-1)
    for c in((r,r),(w-r-1,r),(r,h-r-1),(w-r-1,h-r-1)): cv2.circle(a,c,r,255,-1)
    return np.dstack([im,a])
def deck():
    fs=sorted(os.listdir(DECK+r"\карты по одной (PNG)")); L=[]
    for f in fs:
        im=rd(os.path.join(DECK,"карты по одной (PNG)",f))[o:o+th,o:o+tw]; L.append((f[:2],rounded(cv2.resize(im,(CW,CH),interpolation=cv2.INTER_AREA))))
    return L   # 00 рубашка, 01..30
def others(src):  # карты приложения, которых нет в бумажной колоде
    used={os.path.basename(c["src"])[:-4] for c in src if "/v3/" in c["src"]}
    return [rounded(cv2.resize(rd(p),(CW,CH),interpolation=cv2.INTER_AREA)) for p in sorted(glob.glob(APP+r"\cards\v3\*.webp")) if os.path.basename(p)[:-5] not in used]
BG=[cv2.resize(x,(480,720)) for x in (rd(p) for p in sorted(glob.glob("bg/*.jpg"))) if x is not None]
W,H=300,450
def rbg(R):
    k=R.random()
    if k<.75:
        b=R.choice(BG); s=R.uniform(.5,1); w=int(480*s);h=int(720*s);x=R.randint(0,480-w);y=R.randint(0,720-h); b=cv2.resize(b[y:y+h,x:x+w],(W,H))
        if R.random()<.5: b=cv2.flip(b,1)
        return b.copy()
    c=np.array([R.randint(10,245) for _ in range(3)],np.float32); g=np.linspace(R.uniform(.6,1),R.uniform(.6,1.1),H)[:,None,None]
    return np.clip(np.ones((H,W,3),np.float32)*c*g+np.random.normal(0,R.uniform(0,8),(H,W,3)),0,255).astype(np.uint8)
def shot(card,R,hard=1.0):
    b=rbg(R); s=R.uniform(.80,1.12); ang=math.radians(R.gauss(0,5*hard)); cx,cy=W/2+R.gauss(0,9),H/2+R.gauss(0,13)
    hw,hh=W*s/2*.97,H*s/2*.97; P=[]
    for x,y in((-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)):
        P.append([cx+x*math.cos(ang)-y*math.sin(ang)+R.gauss(0,7*hard),cy+x*math.sin(ang)+y*math.cos(ang)+R.gauss(0,9*hard)])
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[CW,0],[CW,CH],[0,CH]]),np.float32(P))
    w=cv2.warpPerspective(card,M,(W,H),flags=cv2.INTER_AREA); a=w[...,3:].astype(np.float32)/255
    im=b*(1-a)+w[...,:3].astype(np.float32)*a
    if R.random()<.35:     # палец на краю
        e=R.choice([(0,R.randint(120,440)),(W,R.randint(120,440)),(R.randint(40,260),H)]); col=np.array([R.randint(90,170),R.randint(120,190),R.randint(170,235)],np.float32)
        m=np.zeros((H,W),np.float32); cv2.ellipse(m,e,(R.randint(18,46),R.randint(14,26)),R.randint(-40,40),0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),1.5)[...,None]; im=im*(1-m)+col*m
    if R.random()<.5:      # блик ламинации
        m=np.zeros((H,W),np.float32); cv2.ellipse(m,(R.randint(0,W),R.randint(0,H)),(R.randint(15,130),R.randint(8,60)),R.randint(0,180),0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),R.uniform(8,34))[...,None]; im=im+m*R.uniform(40,230)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); t=R.uniform(0,6.28); g=(xx/W-.5)*math.cos(t)+(yy/H-.5)*math.sin(t); im=im*(1+g*R.uniform(0,.7))[...,None]
    if R.random()<.3:      # тень руки
        m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.int32([[R.randint(-60,W+60),R.randint(-60,H+60)] for _ in range(4)])],1); im=im*(1-cv2.GaussianBlur(m,(0,0),14)[...,None]*R.uniform(.15,.5))
    im=im*np.array([R.uniform(.72,1.22),R.uniform(.88,1.1),R.uniform(.8,1.28)],np.float32)*R.uniform(.45,1.35)
    im=np.clip(im,0,255); m=im.mean(); im=(im-m)*R.uniform(.65,1.2)+m+R.uniform(0,18)
    hsvk=R.uniform(.55,1.15); gr=im.mean(2,keepdims=True); im=gr+(im-gr)*hsvk
    if R.random()<.6: im=cv2.GaussianBlur(im,(0,0),R.uniform(.4,2.2))
    if R.random()<.2:
        k=R.choice([5,7,9]); K=np.zeros((k,k),np.float32); K[k//2]=1/k; im=cv2.warpAffine(im,np.float32([[1,0,0],[0,1,0]]),(W,H)); im=cv2.filter2D(im,-1,cv2.warpAffine(K,cv2.getRotationMatrix2D((k//2,k//2),R.uniform(0,180),1),(k,k)))
    im=np.clip(im+np.random.normal(0,R.uniform(0,9),im.shape),0,255).astype(np.uint8)
    return cv2.imdecode(cv2.imencode(".jpg",im,[1,R.randint(45,92)])[1],1)
def neg(R):
    im=rbg(R).astype(np.float32)*R.uniform(.5,1.3); im=np.clip(im,0,255).astype(np.uint8)
    if R.random()<.3: x=R.randint(10,120);y=R.randint(10,160); cv2.rectangle(im,(x,y),(x+R.randint(80,170),y+R.randint(120,280)),[R.randint(0,255) for _ in range(3)],-1)
    return im
if __name__=="__main__":
    R=random.Random(1); D=deck(); g=np.vstack([np.hstack([shot(R.choice(D[1:])[1],R) for _ in range(6)]) for _ in range(2)]); cv2.imwrite("sample.jpg",g); print(len(D),len(BG),len(others(json.load(open(DECK+r"\колода.json",encoding="utf8")))))
