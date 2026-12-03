import numpy as np, json, os, cv2
from gen import *
h=np.load("head.npz"); W,b,mu,sd=h["W"],h["b"],h["mu"],h["sd"]
sc=np.abs(W).max(0)/127; Q=np.round(W/sc).astype(np.int8)
v=np.load("f-1.npz"); X=(v["X"].astype(np.float32)-mu)/sd; X/=np.linalg.norm(X,axis=1,keepdims=True)/12
z=X@(Q*sc)+b; print("val после сжатия",(z.argmax(1)==v["Y"]).mean())
O=APP+r"\scan\\"
with open(O+"head.bin","wb") as f: [f.write(a.astype(t).tobytes()) for a,t in((mu,"<f4"),(1/sd,"<f4"),(sc,"<f4"),(b,"<f4"),(Q,"i1"))]
V2={"doc":"p01-doc","don":"p02-don","kom":"p03-kom","kom-3":"p04-kom","kur-2":"p05-kur","maf-2":"p06-maf","maf-4":"p08-maf","maf":"p09-maf","man":"p10-man","man-2":"p11-man","mir-1":"p12-mir","mir-2":"p13-mir","mir-3":"p14-mir","mir-4":"p15-mir","pat":"p16-pat","pri":"p17-pri"}
D=json.load(open(DECK+r"\колода.json",encoding="utf8")); L=[]
fs=sorted(os.listdir(DECK+r"\карты по одной (PNG)"))
for i,f in enumerate(fs):
    im=rd(os.path.join(DECK,"карты по одной (PNG)",f))[o:o+th,o:o+tw]; im=cv2.resize(im,(420,630),interpolation=cv2.INTER_AREA)
    if i: 
        c=D[i-1]; n=os.path.basename(c["src"])[:-4]; k=V2.get(n,n) if "/v2/" in c["src"] else n; L.append({"k":k,"r":c["role"],"n":c["name"].replace(" Feet1sh","")})
    else: k="back"
    cv2.imencode(".webp",im,[cv2.IMWRITE_WEBP_QUALITY,80])[1].tofile(O+k+".webp")
json.dump(L,open(O+"cards.json","w",encoding="utf8"),ensure_ascii=False,separators=(",",":")); print(len(L),len({x["k"] for x in L}),L[:3])
