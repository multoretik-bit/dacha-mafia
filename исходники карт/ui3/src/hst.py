# экраны ведущего и удаление: python hst.py W H T [шаги]
import sys,io
src=io.open("soc.py",encoding="utf8").read().split("with sync_playwright() as p:")[0]
exec(src)
only=sys.argv[4].split(",") if len(sys.argv)>4 else None
bad=0; fs=[]
def ok(n,c,x=""):
    global bad
    if not c: bad+=1
    print("OK " if c else "FAIL",n,"" if c else x)
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and "WebApp" not in m.text and "ERR_" not in m.text and "404" not in m.text and "performance warning" not in m.text and "GL Driver" not in m.text else None)
    pg.evaluate(SEED); pg.evaluate("()=>{__t.setMe({...window.__M.leaderboard[0],canHost:true});window.INV=[];const f=async(n,o)=>{INV.push(o.body);return{data:{ok:true},error:null}};try{__t.sb.functions.invoke=f}catch(e){};if(__t.sb.functions.invoke!==f)Object.defineProperty(__t.sb,'functions',{value:{invoke:f}})}"); pg.wait_for_timeout(2300)
    q=lambda j,*a:pg.evaluate(j,*a); w=pg.wait_for_timeout; c=lambda s:pg.click(s,timeout=5000)
    def sh(n,full=False):
        f=f"{SP}/hst_{T}_{n}.png"; pg.screenshot(path=f,full_page=full,timeout=40000); fs.append(f)
        if q("()=>document.documentElement.scrollWidth>innerWidth"): ok("ширина "+n,False)
        el=q("()=>[...document.querySelectorAll('.bank *,#vSport.mo *,.evk *')].filter(e=>getComputedStyle(e).textOverflow=='ellipsis'&&e.scrollWidth>e.clientWidth+1&&e.offsetParent).map(e=>e.className+':'+e.textContent.slice(0,30))"); 
        if el: ok("многоточие "+n,False,el[:4])
    def step(n,fn):
        if only and n not in only: return
        try: fn()
        except Exception as e:
            global bad; bad+=1; print("FAIL",n,str(e)[:700].replace("\n"," "))
        q("()=>document.querySelectorAll('.veil,.toast').forEach(x=>x.remove())")
    exec(io.open("hst_steps.py",encoding="utf-8").read())
    ims=[Image.open(f).convert("RGB") for f in fs]
    if ims:
        n=6 if len(ims)>6 else len(ims); hh=min(3000,max(i.height for i in ims)); rows=[ims[i:i+n] for i in range(0,len(ims),n)]; o=Image.new("RGB",(n*(ims[0].width+16),sum(min(3000,max(i.height for i in r))+16 for r in rows)),"#777"); y=0
        for r in rows:
            x=0; h=min(3000,max(i.height for i in r))
            for i in r: o.paste(i.crop((0,0,i.width,min(h,i.height))),(x,y)); x+=ims[0].width+16
            y+=h+16
        k=min(1,2000/o.width); o.resize((int(o.width*k),int(o.height*k)),Image.LANCZOS).save(f"{SP}/hst_{T}.jpg",quality=88)
    ok("ошибок нет",not errs,errs[:6]); b.close()
print("ПЛОХО:",bad)
