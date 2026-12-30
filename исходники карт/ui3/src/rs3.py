# обход всех экранов новой Даче настоящим входом: python rs3.py роль тема ширина
import sys; from rsb import *
from PIL import Image
role,th,W=sys.argv[1],sys.argv[2],int(sys.argv[3]); H=844 if W>350 else 640
V=[("hub",None),("plans",None),("map",None),("wld",None),("rank",None),("shop",None),("profile",None),("profile","u3"),("inbox",None),("premium",None),("pay",None),("tree",None),("crew",None),("online",None),("ratings",None),("home",None),("events",None),("sport","volley"),("sport","bunker"),("cevent","c1"),("deck",None),("card",None),("player",None),("host",None),("people",None),("month",None),("fm",None),("requests",None)]
with sync_playwright() as p:
    b,pg,errs=start(p,role,w=W,h=H,theme=th); pg.wait_for_function("()=>document.querySelector('#ehCal')",timeout=15000); pg.wait_for_timeout(1800); fs=[]
    pg.evaluate("()=>{window.__off=1}")
    for v,x in V:
        n=len(errs)
        try: pg.evaluate("([v,x])=>__t.go(v,x)",[v,x])
        except Exception as e: print("GO-ERR",v,str(e)[:160])
        pg.wait_for_timeout(2300 if v=="map" else 750)
        r=pg.evaluate(r"""()=>{const vw=innerWidth,vis=x=>x.offsetHeight&&x.offsetWidth&&getComputedStyle(x).visibility!='hidden';const s=[...document.querySelectorAll('main>section:not([hidden])')][0];const ov=[...document.querySelectorAll('.veil,.sq-view')].filter(vis).pop();
          const t=((ov||s)?.innerText||'').trim(),all=document.body.innerText;const wide=document.documentElement.scrollWidth>vw+1;
          const bad=['только ты','видишь только','Запросы','Тест игр','Анонсы в боте','Выдать PREMIUM','Прежняя Дача','Новая Дача'].filter(k=>all.includes(k));
          const br=[...document.images].filter(i=>i.complete&&!i.naturalWidth&&vis(i)&&!/^blob|^data/.test(i.src)).map(i=>i.src.slice(-40));
          const cut=[...document.querySelectorAll('main>section:not([hidden]) *,.veil *')].filter(e=>vis(e)&&e.children.length===0&&e.textContent.trim()&&getComputedStyle(e).textOverflow==='ellipsis'&&e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.trim().slice(0,40)).slice(0,4);
          return {view:__t.S().view,ov:ov?ov.className.slice(0,40):'',len:t.length,wide,bad,br,un:/undefined|NaN|\[object|null/.test(t)?(t.match(/.{0,20}(undefined|NaN|\[object|null).{0,20}/)||[])[0]:'',cut}}""")
        no=r["wide"] or r["bad"] or r["br"] or r["un"] or r["len"]<15 or r["cut"] or len(errs)>n
        print(("!! " if no else "ok ")+v,x or "",r if no else (r["view"],r["ov"]),errs[n:][:3]); f=f"{SP}/rv_{role}_{len(fs)}.png"; pg.screenshot(path=f); fs.append(f); pg.evaluate("()=>document.querySelectorAll('.veil,.sq-view').forEach(x=>x.remove())")
    b.close()
w=300; hh=int(w*H/W); c=10; ims=[Image.open(f).convert("RGB").resize((w,hh)) for f in fs]; s=Image.new("RGB",(c*(w+6),-(-len(ims)//c)*(hh+6)),"#888")
for i,m in enumerate(ims): s.paste(m,((i%c)*(w+6),(i//c)*(hh+6)))
s.save(f"{SP}/rv_{role}_{th}_{W}.jpg",quality=84); print(s.size)
