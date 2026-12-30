import re,io,sys
src=io.open("soc.py",encoding="utf-8").read(); SEED=re.search(r'SEED=r"""(.*?)"""',src,re.S).group(1)
import hm,gvsrv
from hm import *
hm.boot=gvsrv.boot; W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,"" if c else x)
MOCK=r"""()=>{window.CALLS=[];window.HS={on:false,mode:null,n:null,cc:null,la:null,ln:null};const L=[['u2','Денпасар','ID',-8.7,115.2],['u5','Москва','RU',55.8,37.6],['u6','Москва','RU',55.8,37.6],['u7','Тбилиси','GE',41.7,44.8],['u8','Дубай','AE',25.1,55.3],['u4','Пхукет','TH',7.8,98.3],['u3','Пхукет','TH',7.77,98.32]];window.LST=L;
window.__M.so_here=a=>{CALLS.push(a);if(a.p_do=='on'){HS.on=true;if(a.p_mode){Object.assign(HS,{mode:a.p_mode,n:a.p_n||null,cc:a.p_cc||null,la:a.p_la,ln:a.p_ln})}}if(a.p_do=='off')HS.on=false;const l=LST.map(x=>({u:x[0],n:x[1],cc:x[2],la:x[3],ln:x[4],x:x[0]=='u3'}));if(HS.on&&a.p_do!='bye')l.push({u:'u1',n:HS.n,cc:HS.cc,la:HS.la,ln:HS.ln,x:HS.mode=='spot'});return {me:{...HS},list:l}}}"""
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and "WebApp" not in m.text and "ERR_" not in m.text and "404" not in m.text else None)
    q=lambda j,*a:pg.evaluate(j,*a); q(MOCK); q(SEED); pg.wait_for_timeout(2500)
    sh=lambda n:pg.screenshot(path=f"onl_{T}_{n}.png",timeout=40000)
    CJ=io.open('../cities.json',encoding='utf-8').read(); pg.route('**/soc/cities.json*',lambda r:r.fulfill(status=200,body=CJ,headers={'content-type':'application/json'})); q("()=>{window.GEO=[7.89,98.35];navigator.geolocation.getCurrentPosition=(a,b)=>window.GEO?a({coords:{latitude:GEO[0],longitude:GEO[1],accuracy:20}}):b({code:1})}")
    ok("полоска есть",q("()=>!!document.querySelector('#onlBar .ob')")); ok("выключена",q("()=>/Показать себя/.test(onlBar.innerText)&&/7 онлайн/.test(onlBar.innerText)"),q("()=>window.onlBar?.innerText")); sh("off")
    pg.locator("#onlBar .os").click(); pg.wait_for_timeout(1500); ok("окно",q("()=>!!document.querySelector('.on-sh')")); sh("sheet")
    pg.locator(".on-sh [data-go]").click(); pg.wait_for_timeout(700)
    c=q("()=>CALLS.filter(x=>x.p_do=='on')[0]"); ok("город отправлен",c and c["p_mode"]=="city" and c["p_n"]=="Пхукет",str(c)); ok("включена",q("()=>/Ты онлайн/.test(onlBar.innerText)&&!document.querySelector('.on-sh')"),q("()=>onlBar.innerText")); sh("on")
    pg.locator("#onlBar .ot").click(); pg.wait_for_timeout(500); ok("настройки",q("()=>!!document.querySelector('.on-sh [data-off]')")); sh("set"); q("()=>document.querySelectorAll('.veil,.sq-view').forEach(x=>x.remove())")
    pg.locator("#onlBar .os").click(); pg.wait_for_timeout(500); ok("выключили",q("()=>CALLS.at(-1).p_do=='off'&&/Показать себя/.test(onlBar.innerText)"))
    pg.locator("#onlBar .os").click(); pg.wait_for_timeout(500); ok("второй раз без окна",q("()=>CALLS.at(-1).p_do=='on'&&!document.querySelector('.on-sh')"))
    q("()=>{Object.defineProperty(document,'hidden',{get:()=>window.HID,configurable:true});window.HID=true;document.dispatchEvent(new Event('visibilitychange'))}"); pg.wait_for_timeout(300); ok("свернул",q("()=>CALLS.at(-1).p_do=='bye'"))
    q("()=>{window.HID=false;document.dispatchEvent(new Event('visibilitychange'))}"); pg.wait_for_timeout(400); ok("вернулся сам",q("()=>CALLS.at(-1).p_do=='on'"))
    # точное место без разрешения → город, с разрешением → точка
    pg.locator("#onlBar .ot").click(); pg.wait_for_timeout(400); pg.locator(".on-sh [data-m=spot]").click(); sh("spot"); pg.context.grant_permissions(["geolocation"]); q("()=>{window.GEO=[7.79,98.32];__t.ONL.h=null}"); pg.locator(".on-sh [data-go]").click(); pg.wait_for_timeout(1500); c=q("()=>CALLS.filter(x=>x.p_do=='on').at(-1)"); ok("точка",c["p_mode"]=="spot" and abs(c["p_la"]-7.79)<.01,str(c))
    q("()=>{LST.length=0;__t.ONL.at=0;return __t.onlBeat()}"); pg.wait_for_timeout(400); ok("один",q("()=>!onlBar.querySelector('.of u')&&!onlBar.querySelector('.of .ava')"),q("()=>onlBar.innerHTML")); sh("alone")
    for v in ("rank","shop","crew","profile"):
        q("(v)=>__t.go(v,v=='profile'?'u1':undefined)",v); pg.wait_for_timeout(900); print(v,q("()=>!!document.querySelector('#onlBar .ob')&&getComputedStyle(ui2Tab).display!='none'")); q("()=>scrollTo(0,99999)"); pg.wait_for_timeout(300); sh("v_"+v)
    ok("ширина",not q("()=>document.documentElement.scrollWidth>innerWidth")); print("ошибки",errs[:6]); b.close()
