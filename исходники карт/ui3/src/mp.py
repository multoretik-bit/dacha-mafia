import sys,io,json,prof_base,hm,gvsrv,re,os
from hm import *
from PIL import Image
# python -X utf8 mp.py W H имя шаги   — проверка мафии игрока
W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]; only=sys.argv[4].split(",")
RM="calm" in sys.argv[5:]; LET="let" in sys.argv[5:]
hm.boot=gvsrv.boot
src=io.open("soc.py",encoding="utf-8").read(); SEED=re.search(r'SEED=r"""(.*?)"""',src,re.S)[1]
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,"" if c else x)
NM=["Тигран","Матвей","Алина","Никита","Дениска","АлександраВладимировна","Константин Константинопольский","Max","Марина","Паша","Вика","Артур","Нина","Гоша","Юлия Сергеевна","Стас","Оля","Кирилл","dacha_king_2026","Лёля"]
SEAT={}; ROST=[]
ART=lambda r,p="p02":f"cards/v3/{p}-{r}.webp"
ROLE={"kom":("Комиссар","COM","city"),"maf":("Мафия","MAF","mafia"),"don":("Дон мафии","DON","mafia"),"man":("Маньяк","MAN","solo"),"doc":("Доктор","DOC","city"),"kur":("Любовница","LVR","city"),"pat":("Патрульный","PTR","city"),"pri":("Священник","PRS","city"),"mir":("Мирный житель","CIV","city"),"c_1":("Журналист","ZHU","city"),"c_2":("Крёстный бухгалтер","KRE","mafia")}
def seat(role="kom",n=5,seen=False,phase="setup",rnd=0,art=True,desc="Своя роль ведущего. Ведущий объяснит, что ты делаешь ночью."):
    a=ROLE[role]; SEAT.clear(); SEAT.update({"id":f"seat-{role}-{n}-{seen}","game_id":"g1","seat":n,"user_id":"u1","role_id":role,"role_name":a[0],"role_code":a[1],"team":a[2],"role_desc":desc,"role_art":ART(role) if art and not role.startswith("c_") and role!="don" else ("cards/v3/p03-don.webp" if role=="don" else None),"seen_at":"2026-12-30T10:00:00Z" if seen else None,"alive":True,"created_at":"2026-12-30T10:00:00Z","games":{"id":"g1","status":"live","mafia_sees_family":True,"host_id":"u2","phase":phase,"round":rnd}})
def roster(n,me=5,names=None):
    names=names or NM; L=[x for x in names if x!="Тигран"]; L.insert(min(me,n)-1,"Тигран"); ROST[:]=[{"seat":i+1,"name":L[i],"user_id":("u1" if L[i]=="Тигран" else f"u{(i%17)+2}") if not(i==n-1 and n>8) else None,"tg_photo":None if LET or (i==n-1 and n>8) else f"/faces/{i%18+1}.jpg","tg_username":None,"alive":True} for i in range(n)]
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); fs=[]
    if RM: pg.emulate_media(reduced_motion="reduce")
    pg.on("console",lambda m:errs.append(m.text[:300]) if m.type in("error","warning") and "WebApp" not in m.text and "ERR_" not in m.text and "404" not in m.text and "performance warning" not in m.text and "GL Driver" not in m.text else None)
    def rs(r):
        u=r.request.url
        if "/seats" in u:
            if r.request.method!="GET": return r.fulfill(status=204,body="")
            one="pgrst.object" in (r.request.headers.get("accept") or "")
            if "team=eq.mafia" in u: d=[{"seat":x["seat"],"role_name":n,"user_id":x["user_id"],"guest_name":None if x["user_id"] else x["name"],"profiles":{"nick":x["name"]} if x["user_id"] else None} for x,n in zip([ROST[i] for i in (0,4,5,6) if i<len(ROST)],["Дон мафии","Мафия","Мафия","Крёстный бухгалтер"])]
            else: d=[dict(SEAT)] if SEAT and SEAT.get("id")!="gone" else []
            if "id=eq." in u and "user_id=eq" in u and "games" not in u: d=[{"id":SEAT["id"]}] if SEAT.get("mine",True) else []
            return r.fulfill(status=200,body=json.dumps((d[0] if d else None) if one else d),headers={"content-type":"application/json"})
        r.fallback()
    pg.route("**/rest/v1/seats*",rs); pg.route("**/faces/*",lambda r:r.fulfill(path="faces/"+r.request.url.split("/")[-1].split("?")[0]))
    pg.evaluate(SEED); pg.wait_for_timeout(900)
    q=lambda j,*a:pg.evaluate(j,*a); J=lambda s:q("()=>{"+s+"}")
    def mock(n,me=5,names=None):
        roster(n,me,names); q("(R)=>{window.__M.game_roster=()=>JSON.parse(JSON.stringify(window.ROS));window.ROS=R;window.__M.mark_seen=(a)=>{(window.SEEN??=[]).push(a.seat_id);return null};window.__M.night_state=()=>window.NST||null;window.__M.night_move=(a)=>{(window.NMV??=[]).push(a);NST.mine.push({id:'m'+NMV.length,kind:a.k,round:NST.r,target:a.t,seat:5,sent_at:'x'});return JSON.parse(JSON.stringify(NST))};__t.S().notes={gameId:null,players:[]};const P=JSON.parse(JSON.stringify(window.__M.leaderboard));R.forEach(x=>{const y=P.find(z=>z.id===x.user_id);if(y){y.nick=x.name;y.tg_photo=x.tg_photo}});__t.setPeople(P);const m=P.find(x=>x.id==='u1');__t.setMe({...m})}",ROST)
    def load(): q("()=>__t.loadMyCard()"); pg.wait_for_timeout(250)
    def sh(n,full=False):
        f=f"shots/{T}_{n}.png"; pg.screenshot(path=f,timeout=40000); fs.append(f)
        o=q("()=>{const r=document.querySelector('.mp > .mp-r');return document.documentElement.scrollWidth>innerWidth||(r&&r.id=='mpTab'&&r.scrollWidth>r.clientWidth+1)||(r&&r.id=='mpCard'&&r.dataset.s!='open'&&r.scrollHeight>r.clientHeight+2)}")
        if o: print("FAIL ширина",n)
    leak=lambda:q("(w)=>{const h=document.body.cloneNode(true);h.querySelectorAll('script,template,#vDeck,#vRoles,#vHome').forEach(x=>x.remove());return w.filter(x=>h.innerHTML.includes(x))}",[SEAT["role_name"],SEAT["role_art"] or "%%","p02-kom"])
    def step(n,fn):
        if n not in only: return
        try: fn()
        except Exception as e: print("FAIL",n,str(e)[:400].replace("\n"," "))
        q("()=>document.querySelectorAll('.veil,.toast,.inv-pop').forEach(x=>x.remove())")
    def wait_():
        SEAT.clear(); mock(8); J("__t.my.seat=null;__t.go('home')"); pg.wait_for_timeout(200); J("__t.go('card')"); pg.wait_for_timeout(700); sh("wait"); J("__t.go('notes')"); pg.wait_for_timeout(500); sh("empty")
    def calm():
        SEAT.clear(); mock(8); J("__t.my.seat=null;__t.go('home');__t.go('card')"); pg.wait_for_timeout(300); seat("kom"); q("()=>__t.loadMyCard().then(()=>__t.go('card'))"); pg.wait_for_timeout(250); sh("shutcalm"); ok("без движения: карт в полёте нет",q("()=>!document.querySelector('.dealing')"))
        L=leak(); ok("до открытия роли нет на странице",not L,L); J("document.querySelector('[data-mp=open]').click()"); pg.wait_for_timeout(500); sh("opencalm"); ok("открылась",q("()=>__t.my.open")); ok("движений нет",q("()=>document.getAnimations().filter(a=>a.playState=='running'&&a.effect.getComputedTiming().duration>60&&a.effect.target.closest('.mp')).length==0"),q("()=>document.getAnimations().filter(a=>a.playState=='running').map(a=>(a.animationName||a.transitionProperty||'js')+' '+a.effect.target.className).join('; ')"))
        J("document.querySelector('[data-mp=hide]').click()"); pg.wait_for_timeout(300); L=leak(); ok("спрятал: роли нет",not L,L)
    def deal():
        if RM: return calm()
        SEAT.clear(); mock(8); J("__t.my.seat=null;__t.go('home');__t.go('card')"); pg.wait_for_timeout(300); seat("kom"); q("()=>{__t.loadMyCard().then(()=>__t.go('card'))}")
        q("()=>new Promise(r=>{const f=()=>document.querySelector('.dealing')?r():setTimeout(f,8);f()})")
        # кадры: время анимаций задаём сами
        def at(ms): q("(t)=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=t})",ms)
        for i,t in enumerate((180,520,820,1100,1500)): at(t); pg.wait_for_timeout(60); sh(f"deal{i+1}")
        J("document.getAnimations().forEach(a=>{try{a.finish()}catch{}})"); pg.wait_for_timeout(1300); sh("closed"); L=leak(); ok("до открытия роли нет на странице",not L,L)
        J("document.querySelector('[data-mp=open]').click()"); q("()=>new Promise(r=>{const f=()=>document.querySelector('.mp-c.op')?r():setTimeout(f,5);f()})")
        for i,t in enumerate((250,430,620,800,1050)): at(t); pg.wait_for_timeout(60); sh(f"flip{i+1}")
        J("document.getAnimations().forEach(a=>{try{a.finish()}catch{}})"); pg.wait_for_timeout(500); sh("open"); ok("mark_seen",q("()=>(window.SEEN||[]).length==1"),q("()=>String(window.SEEN)"))
        J("document.querySelector('[data-mp=hide]').click()"); pg.wait_for_timeout(600); sh("shut"); L=leak(); ok("спрятал: роли нет",not L,L)
        J("document.querySelector('.mp-c').click()"); pg.wait_for_timeout(1200); ok("нажал на карту — открылась",q("()=>__t.my.open&&!document.querySelector('#mpCard.first')")); J("__t.go('notes')"); pg.wait_for_timeout(500); ok("ушёл — закрыта",q("()=>!__t.my.open")); L=leak(); ok("ушёл: роли нет",not L,L); J("document.querySelector('#mpTab [data-mp=card]').click()"); pg.wait_for_timeout(300); ok("стек",True); print(q("()=>JSON.stringify(__t.navStack.map(x=>x.v))")); 
        bx=pg.locator(".mp-c").bounding_box(); x=bx["x"]+bx["width"]/2; y=bx["y"]+bx["height"]*.6; pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(x,y-40,steps=3); pg.mouse.move(x,y-90,steps=4); sh("pull"); pg.mouse.up(); pg.wait_for_timeout(1200); ok("потянул вверх — открылась",q("()=>__t.my.open"))
        q("()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));Object.defineProperty(document,'hidden',{value:false,configurable:true})}"); ok("свернул — закрыта",q("()=>!__t.my.open&&!document.querySelector('.mp-f.fr').firstChild"))
        J("__t.go('notes')"); pg.wait_for_timeout(200); J("__t.goBack()"); pg.wait_for_timeout(200); ok("назад со стола — карта",q("()=>__t.S().view=='card'")); J("__t.goBack()"); pg.wait_for_timeout(200); ok("назад с карты — мафия",q("()=>__t.S().view=='home'"),q("()=>__t.S().view"))
    def roles():
        mock(8)
        for r in ("maf","don","man","pat","doc","kur","pri","mir","c_1","c_2"):
            seat(r,seen=True); SEAT["games"]["mafia_sees_family"]=True; J("__t.go('home')"); load(); J("__t.go('card')"); pg.wait_for_timeout(150); J("__t.mpOpen()"); pg.wait_for_timeout(1000); sh("r_"+r)
        SEAT["mine"]=False; SEAT["id"]="x9"; SEAT["seen_at"]=None; J("__t.go('home')"); load(); J("__t.go('card')"); pg.wait_for_timeout(1900); J("__t.mpOpen()"); pg.wait_for_timeout(700); ok("место отдали другому",q("()=>!__t.my.open&&/отдали/.test(document.querySelector('.toast')?.innerText||'')"))
    def night():
        mock(12); seat("kom",seen=True,phase="night",rnd=2); q("()=>{window.NST={on:true,r:2,mine:[{id:'m0',kind:'kom',round:1,target:3,seat:5,answer:'clean',sent_at:'x'}]}}"); J("__t.go('home')"); load(); J("__t.go('card')"); pg.wait_for_timeout(1500); sh("night1")
        J("document.querySelector('[data-nxp][data-seat=\"7\"]').click()"); pg.wait_for_timeout(250); sh("night2"); J("const n=document.querySelector('[data-nxgo]');n.scrollIntoView();n.click()"); pg.wait_for_timeout(700); sh("night3"); ok("ход ушёл",q("()=>window.NMV&&NMV[0].t===7"),q("()=>JSON.stringify(window.NMV)"))
        J("NST.mine[1].answer='mafia';NST.mine[1].seen_at='x';__t.NX.at=0;__t.nxSync()"); pg.wait_for_timeout(500); sh("night4")
    def tab(n,extra=None):
        def f():
            seat("kom",n=min(5,n),seen=True,phase="night",rnd=2); mock(n,min(5,n)); J("window.NST=null;__t.go('home')"); load(); J("__t.go('notes')"); pg.wait_for_timeout(500)
            J("const P=__t.S().notes.players;P.forEach((p,i)=>{p.c=['gray','red','black','gray','gray','black','red'][i%7]});P[1].note='Голосует за Никиту второй раз подряд';P[2].out=true;P[2].outAt=1;if(P[8])P[8].out=true;__t.relSet(P[0].id,P[3].id,'red');__t.relSet(P[1].id,P[3].id,'black');if(P[6])__t.relSet(P[6].id,P[2].id,'red');__t.renderNotes(false)"); pg.wait_for_timeout(600); sh(f"t{n}")
            ov=q("()=>{const R=[...document.querySelectorAll('.mp-s')].map(s=>({n:s.dataset.pid,a:s.querySelector('.pt-a').getBoundingClientRect(),b:s.querySelector('.pn-n').getBoundingClientRect(),w:s.querySelector('.pn-n')})),o=[];const h=(p,q)=>p.left<q.right-1&&p.right-1>q.left&&p.top<q.bottom-1&&p.bottom-1>q.top;R.forEach((x,i)=>{if(x.w.scrollWidth>x.w.clientWidth+1)o.push('узко '+x.w.textContent);if(x.b.left<0||x.b.right>innerWidth)o.push('край '+x.n);R.forEach((y,j)=>{if(j>i&&h(x.b,y.b))o.push(x.n+'/'+y.n);if(j!==i&&h(x.b,y.a)){const cx=(y.a.left+y.a.right)/2,cy=(y.a.top+y.a.bottom)/2;if(Math.hypot(cx-Math.max(x.b.left,Math.min(cx,x.b.right)),cy-Math.max(x.b.top,Math.min(cy,x.b.bottom)))<y.a.width/2)o.push('имя/лицо '+x.n+'/'+y.n)}})});return o}"); ok(f"наезды {n}",not ov,ov); print("  портрет",q("()=>[__t.MP.lay.sz,__t.MP.lay.zig,Math.round(__t.MP.lay.H)].join()"),"прокрутка",q("()=>{const r=document.querySelector('#mpTab');return r.scrollHeight-r.clientHeight}"))
            pid="s2"; q("(p)=>{const s=document.querySelector(`.mp-s[data-pid=${p}] .pt`);s.click()}",pid); pg.wait_for_timeout(700); sh(f"t{n}s")
        return f
    def sheet():
        seat("kom",n=5,seen=True,phase="night",rnd=2); mock(8,5); J("window.NST=null;__t.go('home')"); load(); J("__t.go('notes')"); pg.wait_for_timeout(500); 
        bx=pg.locator(".mp-s[data-pid=s6] .pt-a").bounding_box(); pg.mouse.click(bx["x"]+20,bx["y"]+20); pg.wait_for_timeout(500); ok("открылась",q("()=>__t.MP.pid=='s6'"))
        N="()=>__t.S().notes.players.find(p=>p.id=='s6')"
        pg.click("[data-mt=black]"); pg.click("[data-mq='1']"); pg.click("[data-mq='0']"); ok("пометки",q(N)["note"]=="Молчит, голосует за меня" and q(N)["c"]=="black",q(N)); pg.click("[data-mq='1']"); ok("снял пометку",q(N)["note"]=="Голосует за меня",q(N)["note"])
        pg.fill("#mpSh textarea","Голосует за меня. Спорит с Никитой и всё время меняет версию, смотреть вторую ночь"); pg.wait_for_timeout(500); sh("typing"); ok("сохранилось",q("()=>JSON.parse(localStorage.getItem('dachaMafia.v1')).notes.players.find(p=>p.id=='s6').note.includes('Спорит')"))
        pg.click("[data-mr=red]"); pg.wait_for_timeout(300); sh("pick"); pg.click("[data-mk=s3]"); pg.click("[data-mk=s8]"); pg.wait_for_timeout(200); sh("pick2"); pg.click("[data-ms=done]"); pg.click("[data-mr=black]"); pg.click("[data-mk=s5]"); pg.click("[data-ms=done]"); pg.wait_for_timeout(400); sh("rels")
        h=pg.locator("#mpSh header").bounding_box(); y=h["y"]+20; pg.mouse.move(W*.6 if W<900 else h["x"]+250,y); pg.mouse.down(); pg.mouse.move((W*.6 if W<900 else h["x"]+250)-120,y,steps=6); pg.mouse.up(); pg.wait_for_timeout(400); ok("свайп",q("()=>__t.MP.pid=='s7'"),q("()=>__t.MP.pid")); pg.click("[data-ms=out]"); pg.wait_for_timeout(300); sh("out"); J("__t.goBack()"); pg.wait_for_timeout(300); pg.wait_for_timeout(400); ok("назад закрывает карточку",q("()=>!__t.MP.pid&&__t.S().view=='notes'"))
        a=pg.locator(".mp-s[data-pid=s1] .pt-a").bounding_box(); c=pg.locator(".mp-s[data-pid=s3] .pt-a").bounding_box(); pg.mouse.move(a["x"]+20,a["y"]+20); pg.mouse.down(); pg.wait_for_timeout(480); pg.mouse.move(c["x"]+30,c["y"]+30,steps=8); sh("drag"); pg.mouse.up(); pg.wait_for_timeout(500); o=q("()=>__t.S().notes.players.map(p=>p.id).join()"); ok("пересадка",o.startswith("s2,s3,s1"),o); sh("moved")
        q("()=>{document.querySelector('.mp-s[data-pid=s5] .pt').click()}"); pg.wait_for_timeout(500); sh("self")
    def old():
        J("document.documentElement.classList.remove('soc');__t.go('card')"); pg.wait_for_timeout(500); Z=q("()=>({mp:[...document.querySelectorAll('.mp')].map(e=>e.id||e.className),tb:document.querySelector('#topbar').hidden,nc:document.querySelector('#nightCol').parentElement.id})"); ok("старый вид карты","vCard" not in Z["mp"] and not Z["tb"] and Z["nc"]=="vCard",Z); sh("oldcard"); J("__t.go('notes')"); pg.wait_for_timeout(500); sh("oldnotes")
    for n,f in [("wait",wait_),("deal",deal),("roles",roles),("night",night),("t5",tab(5)),("t8",tab(8)),("t10",tab(10)),("t12",tab(12)),("t16",tab(16)),("t20",tab(20)),("sheet",sheet),("old",old)]: step(n,f)
    ok("ошибок нет",not errs,errs[:8]); b.close()
c=min(6,len(fs)); w=390 if W<900 else 700; hh=int(w*H/W); s=Image.new("RGB",(c*(w+8),-(-len(fs)//c)*(hh+8)),"#777")
for i,f in enumerate(fs): s.paste(Image.open(f).convert("RGB").resize((w,hh)),((i%c)*(w+8),(i//c)*(hh+8)))
s.save(f"shots/_{T}.jpg",quality=88); print(len(fs),"снимков")
