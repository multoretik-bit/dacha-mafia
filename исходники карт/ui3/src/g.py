# снимки планеты: python -X utf8 g.py W H имя шаги
import sys,re,io,json,hm,gvsrv
from hm import *
from PIL import Image
W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]; only=sys.argv[4].split(",") if len(sys.argv)>4 else None
SEED=re.search(r'SEED=r"""(.*?)"""',io.open("soc.py",encoding="utf-8").read(),re.S).group(1)
def boot(p,w,h):
    b,pg,errs=gvsrv.boot(p,w,h); CJ=io.open("cities.json",encoding="utf-8").read()
    pg.route("**/soc/cities.json*",lambda r:r.fulfill(status=200,body=CJ,headers={"content-type":"application/json"})); return b,pg,errs
hm.boot=boot
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,"" if c else x)
AV=["mafia","beach","party","sunset","boat"]
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and not any(k in m.text for k in("WebApp","ERR_","404","GL Driver","performance warning","Max vertices")) else None)
    pg.on("console",lambda m:"Max vert" in m.text and print("!!",pg.evaluate("()=>__t.GB.map&&[__t.GB.map.getZoom(),__t.GB.map.getCenter().lng]")) if False else None); pg.evaluate(SEED); pg.wait_for_timeout(700); fs=[]
    q=lambda j,*a:pg.evaluate(j,*a); w=pg.wait_for_timeout
    def sh(n): f=f"{SP}/g_{T}_{n}.png"; pg.screenshot(path=f,timeout=40000); fs.append(f); q("()=>document.documentElement.scrollWidth>innerWidth") and print("FAIL ширина",n)
    rm=lambda:q("()=>document.querySelectorAll('.veil').forEach(x=>x.remove())")
    def ready():
        for i in range(24):
            if q("()=>document.querySelector('#vMap').classList.contains('go')&&__t.GB.map.areTilesLoaded()"): break
            w(500)
        print("готово за",i)
    def planet(): q("()=>__t.go('map')"); ready(); w(2600); sh("planet"); ok("метки",q("()=>__t.GB.N.size")>=3); ok("спутники",q("()=>__t.GB.S.size")==2)
    def spin(): a=q("()=>__t.GB.map.getCenter().lng"); w(2500); b2=q("()=>__t.GB.map.getCenter().lng"); print("вращение",round(a,2),round(b2,2)); ok("крутится",a!=b2)
    def pick():
        q("()=>document.querySelector('[data-gb=dacha]').click()"); w(700); sh("choose"); q("()=>[...document.querySelectorAll('.dc-l button')].find(x=>/Бали/.test(x.innerText)).click()"); w(3200); ready(); w(700); sh("bali"); ok("мафии Пхукета нет",q("()=>!/Мафия/.test(document.querySelector('.gb-row').innerText)&&/Батур/.test(document.querySelector('.gb-row').innerText)"),q("()=>document.querySelector('.gb-row').innerText.slice(0,200)")); ok("запомнилась",q("()=>window.DSET?.join()")=="bali"); print(q("()=>[__t.GB.map.getZoom(),__t.GB.map.getCenter().lng]"))
        q("()=>__t.dchSet('phuket')"); w(3200); ready(); w(700); sh("phuket"); q("()=>document.querySelector('[data-gb=far]').click()"); w(2200); sh("far")
    def dachas():   # на главной выбрана дача — карта сразу открывается на ней
        G={"phuket":(98.35,7.88),"danang":(108.2,16.05),"bali":(115.2,-8.6),"moscow":(37.6,55.75),"spb":(30.3,59.9)}
        for k in ("danang","moscow","spb","bali","phuket","danang"):
            q("()=>__t.go('hub')"); w(500); q("k=>__t.dchSet(k)",k); w(700); q("()=>__t.go('map')"); w(1500); ready(); w(1200)
            c=q("()=>{const c=__t.GB.map.getCenter();return[c.lng,c.lat,__t.GB.map.getZoom()]}"); x,y=G[k]; ok("карта: "+k,abs(c[0]-x)<1.2 and abs(c[1]-y)<1.2 and c[2]>7,str(c)); sh("d_"+k)
    def club(): q("()=>__t.go('map')"); ready(); w(1500); ok("пять дач",q("()=>[...__t.GB.N.keys()].filter(k=>/^d\\|/.test(k)).length")==5,q("()=>[...__t.GB.N.keys()].join(' ')")); q("()=>document.querySelectorAll('.gb-p.club')[2].click()"); w(3000); sh("club"); q("()=>document.querySelector('.gb-c.ppl').click()"); w(700); ok("плитка дачников",q("()=>!!document.querySelector('.pl-sh')")); rm(); q("()=>__t.socMapGo({people:1})"); w(1500); sh("ppl"); rm()
    def online(): q("()=>{const r=document.querySelector('.gb-row'),c=[...r.children].find(x=>/зомби/.test(x.innerText));r.scrollTo({left:c.offsetLeft-14,behavior:'smooth'})}"); w(3000); sh("online")
    def last(): q("()=>{const r=document.querySelector('.gb-row');r.scrollTo({left:r.scrollWidth})}"); w(900); sh("last")
    def zoom(): q("()=>{__t.GB.sel=null;document.querySelector('[data-gb=far]').click()}"); w(1400); q("()=>[...document.querySelectorAll('.gb-p.ev.lab')].find(x=>/ивент/.test(x.innerText))?.click()"); w(1700); ready(); w(700); sh("zoom1"); print(q("()=>[__t.GB.map.getZoom(),__t.GB.N.size]")); q("()=>[...document.querySelectorAll('.gb-p.ev.lab')].find(x=>x.style.visibility!='hidden')?.click()"); w(1700); ready(); w(600); sh("zoom2"); print(q("()=>[__t.GB.map.getZoom(),__t.GB.sel,__t.GB.N.size]"))
    def pt():
        q("()=>{window.PL=null;__t.plPick({then:x=>window.PL=x})}"); w(4500); sh("pick"); pg.fill(".gb-pick input","януй"); w(300); sh("pick2"); q("()=>document.querySelector('.gb-pick [data-p]').click()"); w(3600); sh("pick3"); q("()=>document.querySelector('[data-ok]').click()"); w(200); print(q("()=>window.PL")); q("()=>{__t.plPick({la:55.7639,ln:37.6386,then:x=>window.PL=x})}"); w(4000); sh("pick4"); pg.mouse.move(W/2,H*.4); pg.mouse.down(); pg.mouse.move(W/2-90,H*.4+40,steps=6); pg.mouse.up(); w(900); q("()=>document.querySelector('[data-ok]').click()"); print(q("()=>window.PL"))
    def togo(): q("()=>__t.go('hub')"); w(900); print("после ухода кадров",q("()=>__t.GB.raf")); q("()=>__t.socMapGo({ev:__t.GB.L.find(x=>/Януй/.test(x.x.e.place||''))?.k||__t.GB.L[0].k})"); w(2500); ready(); sh("goev"); q("()=>__t.socMapGo({who:'u7'})"); w(2600); sh("gowho"); print(q("()=>[__t.GB.r,__t.GB.rs,__t.GB.map.getZoom()]"))
    def mode():
        q("()=>__t.go('map')"); ready(); q("()=>__t.go('wld')"); w(1500); q("()=>document.querySelector('.sw-new').click()"); w(700); q("()=>document.querySelector('.sq-veil [data-kind=race]').click()"); w(4000); ok("точки конструктора",q("()=>document.querySelectorAll('.sw-map .sm-pin').length")>3); q("()=>document.querySelectorAll('.sw-map .sm-pin')[0].click()"); q("()=>document.querySelectorAll('.sw-map .sm-pin.loc')[2].click()"); w(400); sh("mode"); rm(); ok("режим",q("()=>{document.querySelector('.sw-m').click();return !!document.querySelector('.sq-veil [data-play]')}")); rm()
        q("()=>__t.go('hub')"); w(500); q("()=>document.querySelector('[data-sqb=find]').click()"); w(400); pg.fill(".sq-in input","най"); w(400); sh("find"); ok("поиск мест",q("()=>/Найхарн/.test(document.querySelector('.sq-res').innerText)")); rm()
    def cpu():
        q("()=>__t.go('map')"); ready(); w(4000); n=q("async()=>{let n=0;const f=()=>n++;__t.GB.map.on('render',f);const a=performance.now();await new Promise(r=>setTimeout(r,3000));__t.GB.map.off('render',f);return n/3}"); print(q("async()=>{let n=0;const t0=performance.now();while(performance.now()-t0<1000){await new Promise(requestAnimationFrame);n++}return n}"),'экран'); print("кадров в секунду",n); q("()=>__t.plPick({})"); w(1500); n=q("async()=>{let n=0;const f=()=>n++;__t.GB.map.on('render',f);await new Promise(r=>setTimeout(r,1500));return n}"); print("под листом",n); rm()
    def drop(): q("()=>__t.go('hub')"); w(300); q("()=>__t.gbDrop()"); q("()=>__t.go('map')"); w(1500); ready(); w(2500); sh("again"); ok("вернулась",q("()=>__t.GB.N.size>=3"))
    def calm(): pg.emulate_media(reduced_motion="reduce"); q("()=>{__t.go('hub');__t.gbDrop();__t.go('map')}"); w(1500); ready(); w(1200); sh("calm"); a=q("()=>__t.GB.map.getCenter().lng"); w(1200); ok("не крутится",a==q("()=>__t.GB.map.getCenter().lng")); pg.emulate_media(reduced_motion="no-preference")
    def join(): q("()=>__t.go('map')"); ready(); q("()=>{window.EVOPEN=null;document.querySelector('.gb-c [data-wopen]').click()}"); w(200); print("evOpen",q("()=>window.EVOPEN")); q("()=>document.querySelector('.gb-c.new').click()"); print("evMake",q("()=>window.EVMAKE")); q("()=>document.querySelector('.gb-c [data-wjoin]').click()"); w(700); q("()=>document.querySelector('[data-gb=by]').click()"); w(200); sh("join")
    def bad():
        q("""()=>{const X='<img src=x onerror=window.PWN=1>"\\'';const P=window.__M.leaderboard;P[4].nick=X;__t.setPeople(P.map(x=>({...x})));const f=window.__M.so_world;window.__M.so_world=()=>{const d=f();(d.city||[]).forEach(c=>{if(c.u==='u5')c.n=X});Object.values(d.ev).forEach(e=>{if(e.city)e.city=X});return d}}"""); q("()=>__t.go('map')"); ready(); q("()=>__t.evwLoad(true)"); w(900); q("()=>{__t.GB.L.forEach(y=>{if(y.x.kind==='community'){y.x.e.title=window.BADT='<img src=x onerror=window.PWN=2>';y.x.e.place='\"><svg onload=window.PWN=3>'}})}"); sh("bad"); ok("чужая разметка не выполнилась",not q("()=>window.PWN"),q("()=>window.PWN"))
    def twice():
        q("()=>__t.go('map')"); ready(); q("()=>{window.NC=0;const f=window.fetch;const b=[...document.querySelectorAll('.gb-c')].find(x=>x.dataset.kind==='community'&&x.querySelector('[data-wjoin]')).querySelector('[data-wjoin]');b.click();b.click();b.click()}"); w(1200); sh("twice"); q("()=>{__t.go('hub');__t.go('map');__t.go('hub');__t.go('map')}"); w(2500); ok("одна карта",q("()=>document.querySelectorAll('#gbMap canvas').length")==1)
    def nogl():
        q("()=>{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){return /webgl/.test(k)?null:g.call(this,k,...a)}}"); q("()=>__t.go('map')"); w(4000); sh("nogl"); q("()=>__t.plPick({})"); w(2500); sh("nogl2"); rm()
    def cards():
        q("()=>__t.go('map')"); ready(); print(q("()=>{const r=document.querySelector('.gb-row');r.style.alignItems='flex-start';const o=[...r.children].map(c=>[c.offsetHeight,c.innerText.slice(0,30).replace(/\\n/g,' ')]);r.style.alignItems='';return o}")); L=q("()=>document.querySelector('.gb-row').children.length"); im=[]
        for i in range(L-1): q("(i)=>{const r=document.querySelector('.gb-row');r.style.scrollSnapType='none';r.scrollLeft=r.children[i].offsetLeft-14}",i); w(250); f=f"{SP}/_card{i}.png"; el=pg.query_selector_all('.gb-c')[i].screenshot(path=f); im.append(Image.open(f).convert("RGB"))
        W0=im[0].width; c=3; hh=max(i.height for i in im); s=Image.new("RGB",(c*(W0+10),-(-len(im)//c)*(hh+10)),"#777"); [s.paste(m,((i%c)*(W0+10),(i//c)*(hh+10))) for i,m in enumerate(im)]; s.save(f"{SP}/g_{T}_cards.png")
    for n,f in [("cards",cards),("mode",mode),("cpu",cpu),("drop",drop),("join",join),("calm",calm),("nogl",nogl),("bad",bad),("twice",twice),("planet",planet),("spin",spin),("pick",pick),("online",online),("last",last),("zoom",zoom),("club",club),("pt",pt),("togo",togo),("dachas",dachas)]:
        if (only and n not in only) or (not only and n in('nogl','bad','twice','cards')): continue
        try: f()
        except Exception as e: print("FAIL",n,str(e)[:300].replace("\n"," "))
    ok("ошибок нет",not errs,errs[:8]); b.close()
if fs:
    c=min(5,len(fs)); w0=390 if W<700 else 780; c=c if W<700 else 2; ims=[Image.open(f).convert("RGB") for f in fs]; hh=int(w0*H/W); s=Image.new("RGB",(c*(w0+8),-(-len(ims)//c)*(hh+8)),"#777")
    for i,m in enumerate(ims): s.paste(m.resize((w0,hh)),((i%c)*(w0+8),(i//c)*(hh+8)))
    s.save(f"{SP}/g_{T}.jpg",quality=90)
