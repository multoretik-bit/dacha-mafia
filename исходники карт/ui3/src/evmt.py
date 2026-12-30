import sys,io,json,re,hm,gvsrv
from hm import *
from urllib.parse import unquote
W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]; only=sys.argv[4].split(",") if len(sys.argv)>4 else None
hm.boot=gvsrv.boot
src=io.open("soc.py",encoding="utf-8").read(); SEED=re.search(r'SEED=r"""(.*?)"""',src,re.S)[1]
bad=0
def ok(n,c,x=""):
    global bad
    if not c: bad+=1
    print("OK " if c else "FAIL",n,"" if c else x)
_,_,CE=data("rich")
def hook(pg):
    F=lambda r,o:r.fulfill(status=200,body=json.dumps(o),headers={"content-type":"application/json"})
    pg.route("**/rest/v1/cevents*",lambda r:F(r,CE))
    pg.route("**/rest/v1/places*",lambda r:F(r,[{"id":"p1","name":"Дача, Раваи","maps_url":None,"lat":7.77,"lng":98.32},{"id":"p2","name":"Кафе Али","maps_url":None,"lat":7.8,"lng":98.33},{"id":"p3","name":"Naiharn Beach","maps_url":None,"lat":7.77,"lng":98.30}]))
    def cs(r):
        q=r.request; u=unquote(q.url)
        if q.method=="POST":
            a=json.loads(q.post_data); e=next(x for x in CE if x["id"]==a["event_id"]); e["csignups"].append({"day":a["day"],"user_id":a["user_id"],"created_at":"2026-12-30T00:00:00Z"})
        else:
            g=lambda k:re.search(k+r"=eq\.([^&]+)",u)[1]; e=next(x for x in CE if x["id"]==g("event_id")); e["csignups"]=[s for s in e["csignups"] if not(s["day"]==g("day") and s["user_id"]==g("user_id"))]
        F(r,[])
    pg.route("**/rest/v1/csignups*",cs)
    pg.route("**/storage/v1/object/public/posts/**",lambda r:r.fulfill(status=200,body=open(SP+"/t_alpha.png","rb").read(),headers={"content-type":"image/png"}))
    def put(a):
        p=a["p"]; i=a["p_id"] or "cNEW"; old=next((x for x in CE if x["id"]==i),None); g=pg_g[0]
        n={"id":i,"title":p["title"],"emoji":p["emoji"],"description":p["text"],"day":p["day"],"start_time":p["time"]+":00","weekly":p["weekly"],"place_id":p["place_id"],"place":p["place"],"pl":None,"price":p["price"],"status":(old or {}).get("status") or "pending","created_by":"u1","created_at":"2026-12-30T00:00:00Z","links":p["links"],"kind":p["kind"],"csignups":(old or {}).get("csignups",[]),"ctrip":[]}
        if old: CE[CE.index(old)]=n
        else: CE.append(n)
    def dec(i): next(x for x in CE if x["id"]==i)["status"]="approved"
    pg.expose_function("pyput",put); pg.expose_function("pydec",dec)
    pg.evaluate("""()=>{const M=window.__M;window.SX=M.so_world();const cp=o=>JSON.parse(JSON.stringify(o));M.so_world=()=>cp(SX);window.PUT=[];window.INV=[];window.TAKE=[];window.OPENED=[];window.open=(u)=>{OPENED.push(u);return null};
      M.so_ev_put=async(a)=>{PUT.push(cp(a));if(window.PUTERR){const e=PUTERR;window.PUTERR=null;throw new Error(e)}const p=a.p,l=p.look;SX.ev[a.p_id||'cNEW']={look:l,online:p.online,la:p.la,ln:p.ln,city:p.city,tz:p.tz,cap:p.cap,min:p.min,need:p.need};await pyput(cp(a));return a.p_id||'cNEW'};
      M.so_take=(a)=>{TAKE.push(a);SX.take=SX.take.filter(t=>!(t.e==a.p_id&&t.d==a.p_day&&t.i==a.p_i));if(a.p_on)SX.take.push({e:a.p_id,d:a.p_day,i:a.p_i,u:'u1'});return cp(SX.take.filter(t=>t.e==a.p_id&&t.d==a.p_day))};
      const f=async(n,o)=>{INV.push(o.body);if(o.body.action=='cevent_decide'){await pydec(o.body.id);return{data:{ok:true,sent:14},error:null}}return{data:{ok:true},error:null}};try{__t.sb.functions.invoke=f}catch(e){}; if(__t.sb.functions.invoke!==f)Object.defineProperty(__t.sb,'functions',{value:{invoke:f}});
      const st={from:()=>({upload:async(p,f)=>{(window.UPL??=[]).push([p,f.type,f.size]);return{data:{},error:null}},getPublicUrl:(p)=>({data:{publicUrl:'https://uiaxlwlllrbulirhtdlo.supabase.co/storage/v1/object/public/posts/'+p}}),remove:async()=>({})})};Object.defineProperty(__t.sb,'storage',{value:st,configurable:true});}""")
pg_g=[None]
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg_g[0]=pg; pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and "WebApp" not in m.text and "ERR_" not in m.text and "404" not in m.text and "performance warning" not in m.text and "GL Driver" not in m.text else None)
    pg.evaluate(SEED); hook(pg); pg.wait_for_timeout(1200); pg.evaluate("()=>{localStorage.setItem('dachaEvHint','1');__t.sp.loaded=false;__t.sp.places=[]}")
    q=lambda j,*a:pg.evaluate(j,*a); w=pg.wait_for_timeout
    def sh(n): 
        pg.screenshot(path=f"{SP}/evm_{T}_{n}.png",timeout=30000)
        if q("()=>document.documentElement.scrollWidth>innerWidth"): print("FAIL ширина",n)
    def step(n,fn):
        if only and n not in only: return
        try: fn()
        except Exception as e: global bad; bad+=1; print("FAIL",n,str(e)[:900].replace("\n"," "))
        q("()=>document.querySelectorAll('.veil,.toast').forEach(x=>x.remove())")
    c=lambda s:pg.click(s,timeout=4000)
    tab=lambda k:(c(f".evk-tabs [data-evk='tab:{k}']"),w(250))
    ev=lambda i,f="":q("([i,f])=>{__t.evOpen({kind:'community',id:i},f||undefined)}",[i,f])
    exec(io.open("evmt_steps.py",encoding="utf-8").read())
    ok("ошибок нет",not errs,errs[:8]); b.close()
print("ПЛОХО:",bad)
