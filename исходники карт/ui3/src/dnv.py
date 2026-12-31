# экраны выбранной дачи: python dnv.py дача тема файл [виды через запятую] [роль]
import sys; from rsb import *
from PIL import Image
k,th,out=sys.argv[1:4]; V=[(v.split(":")+[None])[:2] for v in (sys.argv[4] if len(sys.argv)>4 and sys.argv[4]!="-" else "hub,plans,wld,rank,online,crew,shop,profile,home,events,sport:volley,inbox,premium,sheet").split(",")]; role=sys.argv[5] if len(sys.argv)>5 else "member"
W,H=390,844
with sync_playwright() as p:
    me=me_of(role); b,pg,errs=start(p,role,theme=th,lag=60,ls={"dachaIn:"+me["id"]:k}); pg.wait_for_function("()=>document.querySelector('#ehCal')",timeout=20000); pg.wait_for_timeout(1500); pg.evaluate("()=>{window.__off=1}"); ims=[]
    pg.on("framenavigated",lambda f:print("NAV",f.url[-80:]))
    for v,x in V:
        print(v,end=" ",flush=True)
        try:
            if v=="sheet": pg.evaluate("()=>{__t.go('hub');__t.dchSheet()}")
            else: pg.evaluate("([v,x])=>__t.go(v,x)",[v,x])
        except Exception as e: print("ERR",v,str(e)[:200])
        pg.wait_for_timeout(2300 if v=="map" else 650); f=f"{SP}/dn_t.png"; pg.screenshot(path=f); ims.append(Image.open(f).convert("RGB").resize((330,714),3)); pg.evaluate("()=>{if(!document.querySelector('.dc-sh'))document.querySelectorAll('.veil,.sq-view').forEach(x=>x.remove());else document.querySelector('.dc-sh').remove()}")
    b.close(); c=min(7,len(ims)); s=Image.new("RGB",(c*336,-(-len(ims)//c)*720),"#888")
    for i,m in enumerate(ims): s.paste(m,((i%c)*336,(i//c)*720))
    s.save(f"{SP}/{out}.jpg",quality=88); print(s.size,errs[:6])
