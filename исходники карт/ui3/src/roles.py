import sys
from hm import *
from PIL import Image
role=sys.argv[1]; W=int(sys.argv[2])
ME={"member":dict(),"newbie":dict(games=0,wins=0,id="u99",nick="Новенький",created_at="2026-12-22T03:00:00Z"),"host":dict(canHost=True,is_host=True)}
V=[("hub",None),("plans",None),("home",None),("events",None),("sport","volley"),("sportlist","volley"),("sport","bunker"),("cevent","c1"),("online",None),("crew",None),("ratings",None),("people",None),("month",None),("deck",None),("card",None),("player",None),("host",None),("profile",None),("profile","u3"),("pay",None),("premium",None),("inbox",None),("fm",None),("tree",None),("auth",None)]
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,844)
    assert pg.evaluate("()=>document.documentElement.classList.contains('ui3')")
    if role=="guest": pg.evaluate("()=>{__t.setGrant(false);__t.setMe(null);__t.renderMeBtn()}")
    else: pg.evaluate("(m)=>{__t.setGrant(false);__t.setMe({...window.__M.leaderboard[0],...m});__t.renderMeBtn()}",ME[role])
    fs=[]
    for v,x in V:
        n=len(errs)
        try: pg.evaluate("([v,x])=>__t.go(v,x)",[v,x])
        except Exception as e: print("GO-ERR",v,str(e)[:200])
        pg.wait_for_timeout(900)
        r=pg.evaluate("""()=>{const vw=innerWidth,vis=x=>x.offsetHeight&&x.offsetWidth&&getComputedStyle(x).visibility!='hidden';const s=[...document.querySelectorAll('main>section:not([hidden])')][0];
          const over=document.documentElement.scrollWidth>vw+1;const t=(s?.innerText||'').trim();
          const old=['только ты','видишь только','Запросы','Тест игр','Анонсы в боте','Выдать PREMIUM'].filter(k=>document.body.innerText.includes(k));
          const br=[...document.images].filter(i=>i.complete&&!i.naturalWidth&&vis(i)&&i.src.startsWith('file')).map(i=>i.src.slice(-40));
          return {view:__t.S().view,len:t.length,over,old,br,un:/undefined|NaN|\\[object/.test(t),veil:document.querySelectorAll('.veil').length}}""")
        bad=r["over"] or r["old"] or r["br"] or r["un"] or r["len"]<15 or len(errs)>n
        print("!!" if bad else "ok",v,x or "",r if bad else r["view"],errs[n:]); pg.evaluate("()=>document.querySelectorAll('.veil').forEach(x=>x.remove())")
        f=SP+f"/r_{role}_{len(fs)}.png"; pg.screenshot(path=f); fs.append(f)
    ims=[Image.open(f).resize((W*3//5,506)) for f in fs]; c=13; s=Image.new("RGB",(c*(W*3//5+6),2*512),"#888")
    for i,m in enumerate(ims): s.paste(m,((i%c)*(W*3//5+6),(i//c)*512))
    s.save(SP+f"/roles_{role}{W}.png"); b.close()
