import sys
from hm import *
from PIL import Image
T=sys.argv[1]; W=int(sys.argv[2]); U=sys.argv[3]=="1"
V=[("plans",None),("home",None),("hub",None),("home",None),("events",None),("sport","volley"),("sportlist","volley"),("cevent","c1"),("crew",None),("profile",None)]
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,844)
    pg.evaluate("(u)=>{__t.setMe({...window.__M.leaderboard[0],canHost:false});__t.setGrant(u);__t.ui3Set(u)}",U)
    fs=[]
    for v,x in V:
        pg.evaluate("([v,x])=>__t.go(v,x)",[v,x]); pg.wait_for_timeout(1100); pg.evaluate("()=>scrollTo(0,1e6)"); pg.wait_for_timeout(500)
        f=SP+f"/ad_{T}_{v}.png"; pg.screenshot(path=f); fs.append(f)
        print(v,pg.evaluate("""()=>{const a=[...document.querySelectorAll('.ad')].filter(x=>x.offsetHeight&&getComputedStyle(x).visibility!='hidden');const t=document.getElementById('ui2Tab')?.getBoundingClientRect().top;return a.map(x=>{const r=x.getBoundingClientRect();const cx=r.left+r.width/2;const top=document.elementFromPoint(cx,r.top+r.height/2);return [x.className,getComputedStyle(x).position,Math.round(r.top),Math.round(r.bottom),Math.round(t),x.contains(top)]})}"""))
    ims=[Image.open(f) for f in fs]; ims=[i.resize((390,844)) for i in ims]; s=Image.new("RGB",(390*len(ims),844)); q=0
    for i in ims: s.paste(i,(q,0)); q+=i.width
    s.save(SP+f"/ad_{T}.png"); print("ERRS",errs); b.close()
