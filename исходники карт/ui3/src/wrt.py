import sys,io,re,hm,gvsrv
from hm import *
W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]; only=sys.argv[4].split(",") if len(sys.argv)>4 else None
hm.boot=gvsrv.boot
SEED=re.search(r'SEED=r"""(.*?)"""',io.open("soc.py",encoding="utf-8").read(),re.S)[1]
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,"" if c else x)
GAMES="""()=>{const now=Date.now(),iso=m=>new Date(now-m*6e4).toISOString();__t.W.games=[{id:'g1',kind:'checkers',a:'u10',b:'u1',status:'invite',created_at:iso(1.2),updated_at:iso(1)},{id:'g2',kind:'chess',a:'u1',b:'u3',status:'active',turn:'u1',created_at:iso(9),updated_at:iso(1)},{id:'g3',kind:'durak',a:'u4',players:['u4','u1','u5'],lobby:{u4:'in',u1:'in',u5:'in'},status:'active',turn:'u5',created_at:iso(9),updated_at:iso(1)}];window.GG=__t.W.games}"""
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and not re.search("WebApp|ERR_|404|GPU|WebGL",m.text) else None)
    pg.evaluate(SEED); pg.wait_for_timeout(1200)
    pg.route("**/rest/v1/world_games*",lambda r:r.fulfill(status=200,body=json.dumps(pg_games),headers={"content-type":"application/json"}))
    pg_games=[]
    q=pg.evaluate; J=lambda s:pg.evaluate("()=>{"+s+"}")
    def sh(n,full=False):
        f=f"{SP}/wrs_{T}_{n}.png"; pg.screenshot(path=f,full_page=full,timeout=40000)
        bad=q("()=>document.documentElement.scrollWidth>innerWidth"); 
        if bad: print("FAIL ширина",n)
        cut=q("()=>[...document.querySelectorAll('.pn-n,.igr-t b,.igr-k b,.rr-my b')].filter(x=>x.offsetParent&&x.scrollWidth>x.clientWidth+1).map(x=>x.innerText)")
        if cut: print("FAIL обрезано",n,cut[:6])
    def step(n,fn):
        if only and n not in only: return
        try: fn()
        except Exception as e: print("FAIL",n,str(e)[:300].replace("\n"," "))
        J("document.querySelectorAll('.veil').forEach(x=>x.remove())")
    go=lambda v,w=700:(pg.evaluate("v=>__t.go(...v)",v if isinstance(v,list) else [v]),pg.wait_for_timeout(w))
    tab=lambda k,w=900:(J(f"document.querySelector('[data-rk=\"g:{k}\"]').click()"),pg.wait_for_timeout(w))
    def games():
        go("wld"); sh("games"); sh("gamesF",True)
    def wait():
        global pg_games
        pg.evaluate(GAMES); pg_games=q("()=>GG"); go("wld",1000); sh("wait"); ok("первым стоит приглашение",q("()=>document.querySelector('.igr-inv b').innerText=='Паша зовёт в шашки'"),q("()=>document.querySelector('.igr-inv')?.innerText"))
        J("window.ANS=0;const f=__t.sb.rpc;__t.sb.rpc=(n,a)=>{if(n=='game_answer')window.ANS=a;return f(n,a)};document.querySelector('.igr-y').click()"); pg.wait_for_timeout(700); ok("согласился и за стол",q("()=>ANS&&ANS.ok===true&&__t.S().view=='game'"),q("()=>__t.S().view")); pg_games=[]; J("__t.W.games=[]"); go("wld")
    def ask():
        go("wld"); J("document.querySelector('[data-gm=\"ask:chess\"]').click()"); pg.wait_for_timeout(600); sh("ask2")
        J("window.INV=0;const f=__t.sb.rpc;__t.sb.rpc=(n,a)=>{if(/^game_(invite|create)/.test(n)){window.INV=[n,a];return Promise.resolve({data:'gX',error:null})}return f(n,a)};document.querySelector('.igr-b .pt').click()"); pg.wait_for_timeout(700); ok("шахматы: одно касание зовёт",q("()=>INV&&INV[0]=='game_invite'&&INV[1].k=='chess'"),q("()=>JSON.stringify(INV)")); print("  вид",q("()=>__t.S().view"),"листов",q("()=>document.querySelectorAll('.veil').length"))
        go("wld"); J("document.querySelector('[data-gm=\"ask:poker\"]').click()"); pg.wait_for_timeout(500); J("[...document.querySelectorAll('.igr-b .pt')].slice(0,3).forEach(x=>x.click())"); pg.wait_for_timeout(400); sh("askN"); J("document.querySelector('.igr-b [data-q=go]').click()"); pg.wait_for_timeout(600); ok("покер на четверых",q("()=>INV[0]=='game_create'&&INV[1].opps.length==3&&INV[1].k=='poker'"),q("()=>JSON.stringify(INV)")); go("hub"); go("wld")
    def rank():
        go("rank",1300); sh("all"); sh("allF",True); J("localStorage.removeItem('dachaRk:u1')"); tab("mafia",560); sh("mo1"); pg.wait_for_timeout(60); sh("mo2"); pg.wait_for_timeout(1500); sh("maf"); sh("mafF",True)
        ok("знак после переворота тот же",q("()=>document.querySelector('.rr-b svg').getAttribute('aria-label')=='8-й ранг'")); J("document.querySelector('[data-rk=\"b:w\"]').click()"); pg.wait_for_timeout(600); sh("mafW"); tab("volley"); sh("vol"); tab("foot"); sh("foot"); J("document.querySelector('.rr-0 button').click()"); print("  кнопка футбола:",q("()=>JSON.stringify(window.EVO||0)"))
        go("hub"); go("people"); ok("people ведёт в мафию",q("()=>__t.S().view=='rank'&&__t.RR.g=='mafia'")); J("document.querySelector('.rr-l button').click()"); pg.wait_for_timeout(500); ok("человек",q("()=>__t.S().view=='profile'")); J("__t.goBack()"); pg.wait_for_timeout(500); ok("назад в рейтинг",q("()=>__t.S().view=='rank'&&__t.RR.g=='mafia'")); J("__t.goBack()"); pg.wait_for_timeout(400); ok("назад на главную",q("()=>__t.S().view=='hub'"),q("()=>__t.S().view"))
        for v,g in ((["sportrate","volley"],"volley"),(["sportrate","pool"],"all"),(["month"],"mafia"),(["ratings"],"all")): go(v,300); ok("вход "+v[0],q("()=>__t.S().view=='rank'&&__t.RR.g")==g,q("()=>__t.S().view+__t.RR.g"))
        go("online",300); ok("online ведёт в «Игры»",q("()=>__t.S().view=='wld'"))
    SETR="(o)=>{window.__M.so_ranks=()=>JSON.parse(JSON.stringify(o));__t.RKS.d=null;__t.RKS.at=0}"
    R=lambda u,r,w,n,m=0,last="2026-12-29":{"u":u,"r":r,"s":800-r*40,"p":100 if r==1 else 55,"up":0 if r==1 else 2,"m":m,"n":n,"w":w,"l":n-w,"d":0,"last":last}
    def edge():
        NK=['АлександраВладимировна','Константин Константинопольский','long_nick_from_telegram','Max','Дениска']
        q("(N)=>{const P=__M.leaderboard;N.forEach((n,i)=>{P[i+1].nick=n});__t.setPeople(P)}",NK)
        q(SETR,{"mafia":[R("u1",1,60,80,1),R("u2",2,40,70,-1),R("u3",4,30,60),R("u4",6,20,44),R("u5",9,14,33,2),R("u6",12,3,4),R("u7",20,0,2)],"volley":[R("u2",12,8,12)],"foot":[R("u4",14,5,9),R("u1",18,1,3)]})
        J("localStorage.removeItem('dachaRk:u1')"); go("hub",300); go("rank",900); sh("longAll"); tab("mafia",2300); sh("first"); sh("firstF",True); tab("volley"); sh("one"); tab("foot",2300); sh("two")
        q(SETR,{"mafia":[],"volley":[],"foot":[]}); go("hub",300); go("rank",900); sh("none")
        J("window.__M.so_ranks=()=>{throw new Error('x')};window.__M.so_rank=()=>{throw new Error('x')};__t.RKS.d=null;__t.RKS.at=0;__t.RK.d.clear()"); go("hub",300); go("rank",900); sh("err"); tab("all"); sh("errAll")
    def lng():
        q("(N)=>{const P=__M.leaderboard;N.forEach((n,i)=>{P[i+1].nick=n});__t.setPeople(P)}",['АлександраВладимировна','Константин Константинопольский','long_nick_from_telegram'])
        J("const now=new Date().toISOString();__t.W.games=[2,3,4,5,6].map((i,k)=>({id:'q'+k,kind:['durak','sea2','magnat','chess','nardy'][k],a:'u'+i,b:'u1',status:'invite',created_at:now,updated_at:now}))"); 
        global pg_games
        pg_games=q("()=>__t.W.games"); go("wld",900); sh("lng"); J("document.querySelector('[data-gm=\"ask:sea\"]').click()"); pg.wait_for_timeout(500); sh("lngA"); pg_games=[]
    def prof():
        go("rank",900); go(["profile","u3"],1200); J("const h=__t.rkRow('u3');const e=document.querySelector('#sqPage')||document.querySelector('#vProfile .prof-card');e.insertAdjacentHTML('afterbegin',h)"); pg.wait_for_timeout(300); sh("prof")
    def facep():
        import glob,base64
        from PIL import Image
        F=[]
        for f in sorted(glob.glob("../wp/faces/*.*"))[:14]:
            b0=io.BytesIO(); Image.open(f).convert("RGB").resize((200,200)).save(b0,"JPEG"); F.append("data:image/jpeg;base64,"+base64.b64encode(b0.getvalue()).decode())
        q("(F)=>{const P=__M.leaderboard;P.forEach((p,i)=>{if(F.length)p.tg_photo=F[i%F.length]});__t.setPeople(P)}",F); print("  лиц",len(F))
        q("()=>{localStorage.setItem('dachaRk:u1','{\"mafia\":8}')}"); go("hub",300); go("rank",900); tab("mafia"); sh("fmaf")
        pg.evaluate(GAMES); global pg_games; pg_games=q("()=>GG"); go("wld",1100); sh("fgames"); pg_games=[]
    def sheets():
        J("window.__M.my_events=[]"); go("wld",600)
        for k in ("shash","sea"): pass
    for n,f in [("games",games),("wait",wait),("ask",ask),("rank",rank),("prof",prof),("facep",facep),("lng",lng),("edge",edge)]: step(n,f)
    ok("ошибок нет",not errs,errs[:8]); b.close()
