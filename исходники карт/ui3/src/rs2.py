import sys; from rsb import *
from PIL import Image
role,th=sys.argv[1],sys.argv[2]
with sync_playwright() as p:
    b,pg,errs=start(p,role,theme=th,session=role!="newbie",seen=role!="newbie",lag=500); fs=[]
    for i,t in enumerate((300,700,900,1200,1500,2500)):
        pg.wait_for_timeout(t); f=f"{SP}/rsq_{i}.png"; pg.screenshot(path=f); fs.append(f)
    print("\n".join(pg.evaluate("()=>window.__LOG"))); print(errs[:6]); b.close()
ims=[Image.open(f).convert("RGB").resize((312,675)) for f in fs]; s=Image.new("RGB",(len(ims)*318,675),"#777")
for i,m in enumerate(ims): s.paste(m,(i*318,0))
s.save(f"{SP}/rs2_{role}_{th}.jpg",quality=86)
