# «Ты онлайн» сам понимает, где человек: python -X utf8 onlw.py W H имя
import sys,re,io,json,hm,gvsrv
from hm import *
W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]
SEED=re.search(r'SEED=r"""(.*?)"""',io.open("soc.py",encoding="utf-8").read(),re.S).group(1); MOCK=re.search(r'MOCK=r"""(.*?)"""',io.open("wq/onlt.py",encoding="utf-8").read(),re.S).group(1)
def boot(p,w,h):
    b,pg,errs=gvsrv.boot(p,w,h); CJ=io.open("cities.json",encoding="utf-8").read(); pg.route("**/soc/cities.json*",lambda r:r.fulfill(status=200,body=CJ,headers={"content-type":"application/json"})); return b,pg,errs
hm.boot=boot; bad=0
def ok(n,c,x=""):
    global bad; bad+=not c; print("OK " if c else "FAIL",n,"" if c else str(x)[:300])
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); q=lambda j,*a:pg.evaluate(j,*a); w=pg.wait_for_timeout; q(MOCK); q(SEED); w(1500); cx=pg.context
    sh=lambda n:pg.screenshot(path=f"onlw_{T}_{n}.png",timeout=40000); last=lambda:q("()=>CALLS.filter(x=>x.p_do=='on').at(-1)"); bar=lambda:q("()=>document.querySelector('#onlBar .ot').innerText.replace(/\\n/g,' / ')"); sw=lambda:q("()=>document.querySelector('#onlBar .os').click()"); geo=lambda la,ln:q("(g)=>{window.GEO=g;navigator.geolocation.getCurrentPosition=(a,b)=>window.GEO?a({coords:{latitude:GEO[0],longitude:GEO[1],accuracy:20}}):b({code:1})}",[la,ln])
    def ready():
        for i in range(24):
            if q("()=>document.querySelector('#vMap').classList.contains('go')&&__t.GB.map.areTilesLoaded()"): break
            w(500)
    fresh=lambda:q("()=>{const p=__t.onlPos();if(p){p.t=0;__t.onlPut(p)}__t.ONL.h=null}")
    # 1. смотрю Пхукет, а сам в Дананге
    cx.grant_permissions(["geolocation"]); geo(16.0612,108.2234); q("()=>__t.dchSet('phuket')"); w(300)
    sw(); w(1400); sh("sheet"); t=q("()=>document.querySelector('.on-sh .wh')?.innerText"); ok("окно знает место",t and "Ты в Даче Дананг" in t,t)
    q("()=>document.querySelector('.on-sh [data-go]').click()"); w(1200); c=last(); ok("ушёл Дананг",c and c.get("p_n")=="Дананг" and c.get("p_k")=="danang",c); ok("полоска",bar()=="Ты онлайн / Дача Дананг",bar()); sh("home")
    ok("смотрю по-прежнему Пхукет",q("()=>__t.dchCur()")=="phuket"); ok("я числюсь в Дананге",q("()=>__t.dchOfU('u1')")=="danang")
    # 2. на карте Пхукета меня нет, издалека я на билетике Дананга
    q("()=>__t.go('map')"); w(1500); ready(); w(1400); sh("map_hkt"); ok("на карте Пхукета меня нет",q("()=>!document.querySelector('.gb-p.self:not(.off)')"))
    q("()=>document.querySelector('[data-gb=far]').click()"); w(2600); ready(); w(700); sh("far"); ok("на планете я у Дананга",q("()=>/онлайн 1/.test([...document.querySelectorAll('.gb-p.club')].find(x=>/Дананг/.test(x.getAttribute('aria-label')||''))?.getAttribute('aria-label')||'')"),q("()=>[...document.querySelectorAll('.gb-p.club')].map(x=>x.getAttribute('aria-label')).join('|')"))
    # 3. выключил и включил на карте: карта сама едет туда, где я
    q("()=>__t.dchSet('phuket')"); w(1800); sw(); w(700); ok("выключил",bar()=="Показать себя",bar()); sw(); w(3200); ready(); w(900); sh("map_me"); ok("карта приехала ко мне",q("()=>__t.dchCur()")=="danang" and q("()=>!!document.querySelector('.gb-p.self:not(.off):not(.lab)')"),q("()=>__t.dchCur()"))
    # 4. вне дачи
    geo(12.24,109.19); fresh(); q("()=>__t.onlFind().then(()=>{__t.ONL.at=0;return __t.onlBeat()})"); w(900); c=last(); ok("Нячанг — вне дачи",c.get("p_n")=="Нячанг" and c.get("p_k")=="out",c); ok("полоска вне дачи",bar()=="Ты онлайн / Вне дачи, Нячанг",bar()); q("()=>document.querySelector('[data-gb=far]').click()"); w(2600); ready(); w(700); sh("out"); ok("вне дач меня нет ни в одной",q("()=>__t.dchOfU('u1')")is None)
    q("()=>__t.onlSheet()"); w(900); sh("sheet_out"); t=q("()=>document.querySelector('.on-sh .wh')?.innerText"); ok("окно: вне дачи",t and "Ты вне дачи" in t and "Нячанг" in t,t); q("()=>document.querySelectorAll('.veil,.sq-view').forEach(x=>x.remove())")
    # 5. Хойан — это Дача Дананг, но город свой
    geo(15.88,108.33); fresh(); q("()=>__t.onlFind().then(()=>{__t.ONL.at=0;return __t.onlBeat()})"); w(900); c=last(); ok("Хойан в Даче Дананг",c.get("p_n")=="Хойан" and c.get("p_k")=="danang" and "Дача Дананг" in bar(),str(c)+bar())
    # 6. телефон не даёт место
    cx.clear_permissions(); q("()=>{window.GEO=null;__t.ONL.pos=null;try{localStorage.removeItem('onlPos:u1')}catch{};__t.ONL.h=null;__t.ONL.no=false}"); q("()=>document.querySelector('#onlBar .os').click()"); w(700); sw(); w(1500); sh("no"); t=q("()=>document.querySelector('.on-sh')?.innerText"); ok("без места честно",t and "Не видно, где ты" in t and "Выбрать город" in t,t)
    q("()=>document.querySelector('.on-sh [data-city]').click()"); w(900); q("()=>[...document.querySelectorAll('.gb-cl [data-c]')].find(x=>/Дананг/.test(x.innerText)).click()"); w(500); sh("no_pick"); q("()=>document.querySelector('.on-sh [data-go]').click()"); w(1200); c=last(); ok("город руками",c.get("p_n")=="Дананг" and c.get("p_k")=="danang",c); ok("окно закрылось",q("()=>!document.querySelector('.on-sh')"))
    q("()=>__t.go('hub')"); w(500); q("()=>__t.dchSheet()"); w(700); sh("dch"); t=q("()=>document.querySelector('.dc-sh').innerText"); ok("выбор дачи",t and "Какую дачу показать?" in t and t.count("Ты здесь")==1,t)
    print("ПЛОХО:",bad,"ошибки",errs[:5]); b.close()
