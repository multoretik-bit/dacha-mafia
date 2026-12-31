# настоящий вход обычного дачника: страница запускается сама, подменена только сеть и вход через Telegram
import io,re,json,sys,threading,http.server,functools
from datetime import datetime,timedelta,timezone
import prof_base,hm
from hm import SP,P,data
from playwright.sync_api import sync_playwright
R="C:/Users/ТИВИЩКА/Documents/DACHA MAFIA"
class _F:
    def __init__(s): s.ev=[]; s.rt=[]
    def route(s,u,f): s.rt.append((u,f))
    def evaluate(s,j,*a): s.ev.append(j)
    def __getattr__(s,n): return lambda *a,**k:None
def _grab():
    f=_F(); b0,sl=hm.boot,hm._slot; hm.boot=lambda p,w,h:(None,f,[]); hm._slot=lambda *a:None
    try: hm.launch(None,"rich")
    finally: hm.boot,hm._slot=b0,sl
    j=[x for x in f.ev if "window.__M={" in x][0]; assert "window.__t.go('hub')" in j
    s=io.open(SP+"/soc.py",encoding="utf-8").read(); i=s.index('SEED=r"""')+9; k=s.index('"""',i); seed=s[i:k]; c=seed.index("localStorage.clear();"); return j.replace("window.__t.go('hub')",""),seed[:c]+"}",f.rt
JM,SEED,RT=_grab()
TGJS="""(()=>{const th=%s,ev={};window.Telegram={WebApp:{initData:'query_id=AA&user='+encodeURIComponent(JSON.stringify({id:777,first_name:'Тест'}))+'&hash=x',initDataUnsafe:{user:{id:777},start_param:%s},version:'8.0',platform:'ios',colorScheme:th,themeParams:{},isExpanded:true,viewportHeight:innerHeight,viewportStableHeight:innerHeight,safeAreaInset:{top:0,bottom:0},contentSafeAreaInset:{top:0,bottom:0},ready(){},expand(){},close(){},setHeaderColor(){},setBackgroundColor(){},setBottomBarColor(){},disableVerticalSwipes(){},enableClosingConfirmation(){},disableClosingConfirmation(){},isVersionAtLeast:(v)=>parseFloat(v)<=8,onEvent(n,f){(ev[n]??=[]).push(f)},offEvent(){},openTelegramLink(u){(window.LINKS??=[]).push(u)},openLink(u){(window.LINKS??=[]).push(u)},BackButton:{isVisible:false,show(){this.isVisible=true},hide(){this.isVisible=false},onClick(f){this.f=f},offClick(){}},MainButton:{hide(){},show(){},onClick(){},offClick(){},setText(){}},SettingsButton:{hide(){},show(){},onClick(){}},HapticFeedback:{impactOccurred(){},notificationOccurred(){},selectionChanged(){}},LocationManager:null,showPopup(){},showAlert(){},showConfirm(){}}}})()"""
REC="""(()=>{const L=window.__LOG=[],t0=performance.now();let was='';const f=()=>{const R=document.documentElement,h=document.getElementById('vHub');if(h){const vis=x=>x&&x.offsetHeight>0;const o=[...document.querySelectorAll('.veil,.dx-gate,.ny-pop,.inv-pop,.u2-geo,.toast.on,.pokfx,#blk')].filter(vis).map(x=>x.className||x.id).join('|');const s=[R.classList.contains('soc')?'new':'old',document.querySelector('main>section:not([hidden])')?.id||'-',vis(document.querySelector('#vHub>.eh'))?'дом+':'',o].join(' ; ');if(s!==was){was=s;L.push(Math.round(performance.now()-t0)+' '+s)}}requestAnimationFrame(f)};f()})()"""
def me_of(role):
    m={**P[0],"color":None,"tg_id":777,"tg_name":"Тигран","created_at":"2026-05-14T10:00:00Z"}
    if role=="newbie": m={"id":"u99","nick":"Новенький","color":None,"tg_id":777,"tg_username":None,"tg_name":"Вася","tg_photo":None,"games":0,"wins":0,"hosted":0,"is_host":False,"created_at":(datetime.now(timezone.utc)-timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")}
    return m
class H(http.server.SimpleHTTPRequestHandler):
    pre=""
    def log_message(s,*a): pass
    def do_GET(s):
        if s.path.startswith("/__r"):
            d=io.open(SP+"/harness.html",encoding="utf-8").read().replace('<base href="file:///C:/Users/ТИВИЩКА/Documents/DACHA MAFIA/">',''); a="  start();\n})();"; assert d.count(a)==1
            d=d.replace(a,"  window.__PRE&&window.__PRE(window.__t);\n"+a).encode(); s.send_response(200); s.send_header("content-type","text/html; charset=utf-8"); s.send_header("content-length",str(len(d))); s.end_headers(); s.wfile.write(d)
        else: super().do_GET()
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=R)); srv.handle_error=lambda *a:None; threading.Thread(target=srv.serve_forever,daemon=True).start()
def start(p,role="member",w=390,h=844,theme="light",session=True,seen=True,deep="",over="",mode="rich",ls=None,lag=250,q=""):
    hm._slot(); me=me_of(role); maf,sp,ce=data(mode)
    b=p.chromium.launch(channel="chrome",headless=True,args=["--use-angle=d3d11","--enable-gpu","--ignore-gpu-blocklist"]); ctx=b.new_context(viewport={"width":w,"height":h},device_scale_factor=2,has_touch=True,is_mobile=True); pg=ctx.new_page(); pg.set_default_timeout(12000); errs=[]
    pg.on("requestfailed",lambda q:errs.append("НЕТ "+q.url[-60:]+" "+str(q.failure)[:60]) if "127.0.0.1" in q.url else None); pg.on("response",lambda q:errs.append(f"{q.status} "+q.url[-60:]) if q.status>=400 and "127.0.0.1" in q.url else None)
    pg.on("pageerror",lambda e:errs.append("JS "+str(e)[:300])); pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and not re.search(r"WebApp|ERR_|404|performance warning|GL Driver|maximum-scale|viewport",m.text) else None)
    lsd={"dachaTheme":"auto",**({"dachaSeen":"2"} if seen else {}),**({"dacha.coinsIntro."+me["id"]:"1"} if seen else {}),**(ls or {})}
    pg.add_init_script(TGJS%(json.dumps(theme),json.dumps(deep))); pg.add_init_script(REC); pg.add_init_script("try{if(!sessionStorage.__i){sessionStorage.__i=1;const o=%s;for(const k in o)localStorage.setItem(k,o[k])}}catch{}"%json.dumps(lsd))
    lb=[x for x in P if x["id"]!=me["id"]]+[{k:v for k,v in me.items() if k not in("color","tg_id","tg_name","created_at")}]
    extra={"member":"","newbie":"M.coin_my={balance:0,tomatoes:0,owned:[]};M.dacha_xp=0;M.so_lvls=()=>({});M.so_ranks=()=>({mafia:[],volley:[],foot:[]});M.so_rank=()=>({m:new Date(Date.now()+36e5).toISOString().slice(0,8)+'01',now:true,left:9000,list:[],me:{k:null,sum:0},prize:[500,300,200,100,100,50,50,50,50,50],steps:[[100,20],[300,50],[700,100],[1500,200],[3000,400]].map(([n,c])=>({n,c,got:false}))});M.so_who=()=>[];M.so_pulse=()=>[];","host":"M.can_host=true;","sport":""}[role]
    pg.add_init_script("""window.__PRE=(t)=>{const P=%s,ME=%s;(%s)(P);const M=window.__M;window.me0=ME.id;(%s)();window.me0=ME.id;Object.assign(M,{can_grant_premium:false,can_host:false,premium_ids:[],so_on:true,dw_perk_list:[],social_on:true,invites_mine:[]});%s;%s
      let ses=%s;const S0={user:{id:ME.id,user_metadata:{tg_id:'777'}},access_token:'x',refresh_token:'y'},lag=(v)=>new Promise(r=>setTimeout(()=>r(v),%d));const A=t.sb.auth;A.getSession=()=>lag({data:{session:ses?S0:null}});A.setSession=()=>{ses=true;return lag({data:{session:S0}})};A.signOut=()=>lag({});A.onAuthStateChange=()=>({data:{subscription:{unsubscribe(){}}}});
      t.sb.realtime.setAuth=async()=>{};Object.defineProperty(t.sb,'functions',{value:{invoke:async(n,o)=>{(window.TG??=[]).push(o?.body);await lag();return {data:o?.body?.action==='auth'?{access_token:'x',refresh_token:'y'}:{ok:true,list:[]},error:null}}}});
      window.RP=[];t.sb.rpc=async(n,a)=>{RP.push(n);await lag();if(n in M){try{const v=typeof M[n]==='function'?M[n](a||{}):M[n];return{data:v,error:null}}catch(e){return{data:null,error:{message:e.message}}}}return{data:({dacha_xp:2410,player_stats:[],sport_stats:[]})[n]??null,error:null}}}"""%(json.dumps(lb),json.dumps(me),JM.replace("%%","%"),SEED,extra,over,"true" if session else "false",lag))
    F=lambda o:(lambda r:r.fulfill(status=200,body=json.dumps(o),headers={"content-type":"application/json"}))
    pg.route("**/*supabase.co/**",prof_base.route)
    for u,f in RT: pg.route(u,f)
    if mode!="rich": pg.route("**/rest/v1/events*",F(maf)); pg.route("**/rest/v1/sport_events*",F(sp)); pg.route("**/rest/v1/cevents*",F(ce))
    if role=="sport": pg.route("**/rest/v1/sport_hosts*",F([{"sport":"volley","user_id":me["id"]}]))
    def prof(r):
        u=r.request.url
        if "tg_id" in u and "id=eq." in u: return F(me)(r)
        return prof_base.route(r)
    pg.route("**/rest/v1/profiles*",prof); pg.route("**/telegram.org/**",lambda r:r.fulfill(status=200,body="",content_type="text/javascript"))
    pg.route("**/?build=*",lambda r:r.abort()); pg.goto(f"http://127.0.0.1:{srv.server_port}/__r{q}",timeout=45000); return b,pg,errs
