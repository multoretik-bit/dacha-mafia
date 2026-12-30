# снимки экранов ведущего в новом оформлении: python hp.py W H T view[:arg],...
import sys,io
src=io.open("soc.py",encoding="utf8").read().split("with sync_playwright() as p:")[0]
exec(src)
views=sys.argv[4].split(",")
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and "WebApp" not in m.text and "ERR_" not in m.text and "404" not in m.text and "performance warning" not in m.text and "GL Driver" not in m.text else None)
    pg.evaluate(SEED); pg.evaluate("()=>__t.setMe({...window.__M.leaderboard[0],canHost:true})"); pg.wait_for_timeout(2500); fs=[]
    for v in views:
        k,_,a=v.partition(":"); pg.evaluate("([k,a])=>{document.querySelectorAll('.veil').forEach(x=>x.remove());__t.go(k,a||undefined)}",[k,a]); pg.wait_for_timeout(1800)
        f=f"{SP}/hp_{T}_{k}{a}.png"; pg.screenshot(path=f,full_page=True,timeout=40000); fs.append(f)
        if pg.evaluate("()=>document.documentElement.scrollWidth>innerWidth"): print("FAIL ширина",v)
    ims=[Image.open(f).convert("RGB") for f in fs]; h=min(3400,max(i.height for i in ims)); o=Image.new("RGB",(sum(i.width+16 for i in ims),h),"#777"); x=0
    for i in ims: o.paste(i.crop((0,0,i.width,min(h,i.height))),(x,0)); x+=i.width+16
    k=min(1,2000/o.width); o.resize((int(o.width*k),int(o.height*k)),Image.LANCZOS).save(f"{SP}/hp_{T}.jpg",quality=88); print("ERR",errs[:6])
    b.close()
