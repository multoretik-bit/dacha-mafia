# квадратные рамки вокруг лиц: все дачники — PREMIUM, обходим экраны и ищем рамку или тень у некруглой обёртки лица
import sys,re,io,hm,gvsrv
from hm import *
W=int(sys.argv[1]); H=int(sys.argv[2])
SEED=re.search(r'SEED=r"""(.*?)"""',io.open("soc.py",encoding="utf-8").read(),re.S).group(1); MOCK=re.search(r'MOCK=r"""(.*?)"""',io.open("wq/onlt.py",encoding="utf-8").read(),re.S).group(1)
def boot(p,w,h):
    b,pg,errs=gvsrv.boot(p,w,h); CJ=io.open("cities.json",encoding="utf-8").read(); pg.route("**/soc/cities.json*",lambda r:r.fulfill(status=200,body=CJ,headers={"content-type":"application/json"})); return b,pg,errs
hm.boot=boot
SCAN="""()=>{const o=new Set(),vis=(e)=>{const r=e.getBoundingClientRect();return r.width>8&&r.height>8};document.querySelectorAll('.prem,.ava').forEach(e=>{for(let x=e,i=0;x&&i<3;x=x.parentElement,i++){if(!vis(x))continue;const c=getComputedStyle(x),r=x.getBoundingClientRect();if(i&&(r.width>e.getBoundingClientRect().width*1.25||r.height>e.getBoundingClientRect().height*1.25))break;const fr=(c.boxShadow!=='none'&&!/rgba\\(0, 0, 0, 0\\)/.test(c.boxShadow))||(parseFloat(c.borderTopWidth)>0&&c.borderTopStyle!=='none')||(c.outlineStyle!=='none'&&parseFloat(c.outlineWidth)>0);const br=c.borderTopLeftRadius,ok=br.includes('%')?parseFloat(br)>=50:parseFloat(br)>=Math.min(r.width,r.height)/2-1;if(fr&&!ok)o.add((x.className||x.tagName)+' в .'+(x.parentElement?.className||x.parentElement?.id||'?')+' радиус '+br)}});return[...o]}"""
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); q=lambda j,*a:pg.evaluate(j,*a); w=pg.wait_for_timeout; q(MOCK); q(SEED); w(1500)
    q("()=>{__t.people_().forEach(x=>__t.premiumIds_().add(x.id));['u1','u2'].forEach(u=>__t.premIcons.set(u,'f:man'));HS={on:true,mode:'city',n:'Пхукет',cc:'TH',la:7.9,ln:98.3};__t.ONL.at=0;return __t.onlBeat()}"); w(500)
    bad=0
    def look(n):
        global bad
        L=q(SCAN); bad+=len(L); print(("ПЛОХО " if L else "ok    ")+n,"; ".join(L)[:600])
    for v in ["hub","crew","map","wld","rank","shop","profile","inbox","online","bank"]:
        try:
            q("(v)=>__t.go(v,v==='profile'?'u2':undefined)",v); w(1800); look(v); q("()=>scrollTo(0,900)"); w(500); look(v+" ниже"); q("()=>{document.querySelectorAll('.veil').forEach(x=>x.remove());scrollTo(0,0)}")
        except Exception as e: print("—",v,str(e)[:120])
    for n,js in [("кто онлайн","__t.go('map')||0"),("поиск","__t.sqSearch(1)"),("выбор дачи","__t.dchSheet()"),("полоска","__t.onlSheet()"),("мафия","__t.gmAsk&&__t.gmAsk('mafia')")]:
        try: q("()=>{try{return "+js+"}catch(e){return ''+e}}"); w(1300); look(n); q("()=>document.querySelectorAll('.veil,.sq-view').forEach(x=>x.remove())")
        except Exception as e: print("—",n,str(e)[:120])
    print("ПЛОХО:",bad,"ошибки",[e for e in errs][:4]); b.close()
