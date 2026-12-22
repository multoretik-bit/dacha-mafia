from PIL import Image
import numpy as np, os
im=Image.open('art/logo2.png').convert('RGB'); a=np.asarray(im).astype(float)
key=np.array([255,0,255.]); d=np.sqrt(((a-key)**2).sum(2)); al=np.clip((d-60)/110,0,1)
c=a.copy(); m=(al<1)&(al>0); c[m]=(a[m]-key*(1-al[m])[:,None])/al[m][:,None]; c=np.clip(c,0,255)
pink=(c[...,0]>c[...,1]+40)&(c[...,2]>c[...,1]+40)&(c[...,0]>90)&(al>0); c[pink]=[11,26,94]
o=Image.fromarray(np.dstack([c,al*255]).astype('uint8'),'RGBA'); o=o.crop(o.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
o.thumbnail((900,900),Image.LANCZOS); o.save('../../world/logo.webp',quality=90,method=6); print(o.size,os.path.getsize('../../world/logo.webp'))
