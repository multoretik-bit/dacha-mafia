import os,numpy as np
from PIL import Image
from scipy import ndimage as ndi
R="C:/Users/ТИВИЩКА/Documents/DACHA MAFIA"; H=R+"/исходники карт/ui3"
src=open(R+"/исходники карт/tree/cut.py",encoding="utf-8").read(); exec(src[src.index("def key(img):"):src.index("def fit(")])
a,_=key(Image.open(H+"/dn.png")); g=a[...,:3].astype(int); a[(g[...,0]>150)&(g[...,2]>150)&(g[...,1]<110),3]=0
e=(a[...,3]>0)&(a[...,3]<250); m=np.minimum(g[...,0],g[...,2]); a[e&(m>g[...,1]+14),:3]=255
# пурпурный отлив внутри красного фонарика и дырочка кольца — к чистому красному
core,n=ndi.label((a[...,3]>120)&(a[...,:3].min(axis=2)<150)); sz=ndi.sum(core>0,core,range(n+1)); core[sz[core]<3000]=0; ix=ndi.distance_transform_edt(core==0,return_distances=False,return_indices=True); lab=np.where(a[...,3]>40,core[ix[0],ix[1]],0); P=[]
for i,sl in enumerate(ndi.find_objects(lab),1):
    if sl is None: continue
    if (lab==i).sum()<4000: continue
    b=a.copy(); b[(lab!=i)&(lab>0),3]=0; b[~ndi.binary_dilation(lab==i,iterations=2),3]=0; P.append((sl[0].start>620,sl[1].start,Image.fromarray(b[sl])))
P.sort(key=lambda q:q[:2]); print(len(P)); out=[]
for nm,(_,_,im) in zip(["dn-dragon","dn-lamp","dn-boat","dn-banhmi","dn-home"],P):
    if nm=="dn-dragon": o=im.resize((720,round(im.height*720/im.width)),Image.LANCZOS)
    else:
        S=160 if nm=="dn-home" else 264; k=(S-4)/max(im.size); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS); o=Image.new("RGBA",(S,S),(255,255,255,0)); o.paste(im,((S-im.width)//2,(S-im.height)//2))
    p=f"{R}/ui3/{nm}.webp"; o.save(p,quality=88,method=6); print(nm,o.size,os.path.getsize(p)//1024,"КБ"); out.append(o)
s=Image.new("RGB",(1100,640),(226,43,34)); s.paste(out[0],(10,10),out[0]); x=10
for o in out[1:]: s.paste(o,(x,330),o); x+=270
s.save("dn_cut.png")
