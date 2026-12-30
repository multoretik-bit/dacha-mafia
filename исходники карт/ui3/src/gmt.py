# «плюс»: настоящая мафия, волейбол, футбол. python gmt.py W H T [ideas,mafia,busy,volley,weekly,edit,guest,dacha]
import sys,io,json,re
from urllib.parse import unquote
src=io.open("soc.py",encoding="utf8").read().split("with sync_playwright() as p:")[0]
exec(src)
only=sys.argv[4].split(",") if len(sys.argv)>4 else None
bad=0; fs=[]; LOG=[]
def ok(n,c,x=""):
    global bad
    if not c: bad+=1
    print("OK " if c else "FAIL",n,"" if c else x)
import hm
EV,SPL,_=hm.data("rich"); PLS=[{"id":"p1","name":"Дача, Раваи","maps_url":None,"lat":7.77,"lng":98.32},{"id":"p2","name":"Ali's BBQ","maps_url":None,"lat":7.8,"lng":98.33},{"id":"p3","name":"Naiharn Beach","maps_url":None,"lat":7.77,"lng":98.30}]; SER=[]
def hook(pg):
    def F(r,o,s=200): r.fulfill(status=s,body=json.dumps(o),headers={"content-type":"application/json"})
    def flt(L,u):
        for k,op,v in re.findall(r"[?&](id|day|series_id|status|sport)=(eq|gte|lt|neq)\.([^&]+)",u):
            f={"eq":lambda a,b:a==b,"gte":lambda a,b:a>=b,"lt":lambda a,b:a<b,"neq":lambda a,b:a!=b}[op]; L=[x for x in L if f(str(x.get(k)),v)]
        return L
    def tab(name,L,blank):
        def h(r):
            q=r.request; u=unquote(q.url); one="object" in (q.headers.get("accept") or "")
            if q.method=="GET":
                R=flt(L,u); return F(r,(R[0] if R else None) if one else R)
            b=json.loads(q.post_data or "{}"); LOG.append([name,q.method,b,u.split("?")[1] if "?" in u else ""])
            if q.method=="POST":
                if ERR[0]: e=ERR[0]; ERR[0]=None; return F(r,e,409)
                n={**blank,**b,"id":f"{name}{len(LOG)}"}; o=next((x for x in L if name=="events" and x["day"]==b.get("day")),None)
                if o: o.update(b); n=o
                else: L.append(n)
                return F(r,{"id":n["id"]} if one else [n],201)
            R=flt(L,u)
            for x in R: x.update(b)
            return F(r,{"id":R[0]["id"]} if one and R else R) if R or not one else F(r,{"code":"PGRST116","message":"no rows"},406)
        pg.route(f"**/rest/v1/{name}?*",h); pg.route(f"**/rest/v1/{name}",h)
    tab("events",EV,{"signups":[],"pl":None,"note":None,"status":"open"}); tab("sport_events",SPL,{"sport_signups":[],"sport_results":[],"series_id":None,"note":None,"status":"open","place":None}); tab("sport_series",SER,{"active":True}); tab("places",PLS,{})
    def rpc(n,a):
        LOG.append(["rpc",n,a,""])
        if n=="set_date_host":
            L=EV if a["g"]=="mafia" else SPL; k="signups" if a["g"]=="mafia" else "sport_signups"; e=next(x for x in L if x["id"]==a["e"]); e[k]=[s for s in e[k] if s["role"]!="host"]+(hm.su([int(a["u"][1:])],"host") if a["u"] else [])
        if n=="ensure_sport_events":
            from datetime import date,timedelta
            t=date.fromisoformat(hm.D(0))
            for s in SER:
                for i in range(28):
                    d=t+timedelta(days=i)
                    if s.get("active",True) and (d.weekday()+1)%7==s["dow"] and not any(x.get("series_id")==s["id"] and x["day"]==str(d) for x in SPL): SPL.append({"id":f"g{s['id']}{i}","sport":s["sport"],"day":str(d),"start_time":s["start_time"]+":00","price":s["price"],"place_id":s["place_id"],"place":None,"note":s["note"],"series_id":s["id"],"status":"open","created_by":"u1","sport_signups":[],"sport_results":[]})
    pg.expose_function("pyrpc",rpc)
    pg.evaluate("()=>{const M=window.__M;for(const n of ['set_date_host','ensure_sport_events'])M[n]=async(a)=>{await pyrpc(n,a||null);return null};window.INV=[];const f=async(n,o)=>{INV.push(o.body);return{data:{ok:true},error:null}};try{__t.sb.functions.invoke=f}catch(e){};if(__t.sb.functions.invoke!==f)Object.defineProperty(__t.sb,'functions',{value:{invoke:f}})}")
ERR=[None]
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and "WebApp" not in m.text and "ERR_" not in m.text and "404" not in m.text and "performance warning" not in m.text and "GL Driver" not in m.text and "409" not in m.text and "406" not in m.text else None)
    pg.evaluate(SEED); hook(pg); pg.evaluate("()=>{__t.setMe({...window.__M.leaderboard[0],canHost:true});__t.setGrant(true)}"); pg.wait_for_timeout(1500); pg.evaluate("async()=>{localStorage.setItem('dachaEvHint','1');__t.ev.loaded=false;__t.sp.loaded=false;await __t.loadSports()}"); pg.wait_for_timeout(500)
    q=lambda j,*a:pg.evaluate(j,*a); w=pg.wait_for_timeout; c=lambda s:pg.click(s,timeout=5000)
    tab=lambda k:(c(f".evk-tabs [data-evk='tab:{k}']"),w(250))
    tx=lambda s:q("(s)=>document.querySelector(s)?.textContent||''",s)
    def sh(n):
        f=f"{SP}/gmt_{T}_{n}.png"; pg.screenshot(path=f,timeout=40000); fs.append(f)
        if q("()=>document.documentElement.scrollWidth>innerWidth"): ok("ширина "+n,False)
    def clr(): q("()=>document.querySelectorAll('.veil,.toast').forEach(x=>x.remove())")
    def step(n,fn):
        if only and n not in only: return
        try: fn()
        except Exception as e:
            global bad; bad+=1; print("FAIL",n,str(e)[:900].replace("\n"," "))
        clr()
    D=hm.D
    def ideas():
        q("()=>{localStorage.removeItem('dachaEvDraft');__t.evMake()}"); w(900); sh("ideas"); t=q("()=>[...document.querySelectorAll('.evk-id .evp-t')].slice(0,4).map(x=>x.textContent)"); ok("первые три",t[:3]==["Мафия","Волейбол","Футбол"],t)
    def mafia():
        q("()=>{localStorage.removeItem('dachaEvDraft');__t.evMake()}"); w(800); c("[data-evk='game:mafia']"); w(600); sh("maf_when"); ok("новая игра",tx(".evk-h > b")=="Новая игра"); ok("три вкладки",q("()=>[...document.querySelectorAll('.evk-tabs button')].map(x=>x.textContent).join()")=="Когда,Где,Детали",q("()=>[...document.querySelectorAll('.evk-tabs button')].map(x=>x.textContent).join()"))
        c("[data-evk='gt:60']"); w(200); q("()=>document.querySelector('.evk-body').scrollTo(0,999)"); w(200); sh("maf_gather"); tab("where"); sh("maf_where"); pg.fill("[data-f=pln]","Вилла у моря"); w(150); ok("поле ссылки",q("()=>!document.querySelector('[data-new]').hidden")); pg.fill("[data-f=map]","maps.app.goo.gl/abc"); w(100); sh("maf_new"); tab("more"); sh("maf_more"); pg.fill("[data-f=de]","Возьми воду"); c("[data-evk='pr:200']"); w(150)
        c("[data-evk=host]"); w(500); sh("maf_pick"); c("[data-pick=u4]"); w(400); ok("ведёт Рома","Рома" in tx(".evk-ho"),tx(".evk-ho")); c("[data-evk=fin]"); w(450); sh("maf_fin"); n=len(LOG); pg.locator("[data-evk='send:quiet']").dblclick(); w(900); sh("maf_joy"); w(2400); sh("maf_done"); L=[x for x in LOG[n:]]; print(json.dumps(L,ensure_ascii=False)[:900])
        P=[x for x in L if x[0]=="events" and x[1]=="POST"]; ok("одна мафия",len(P)==1 and P[0][2]["price"]==200 and P[0][2]["note"]=="Возьми воду" and P[0][2]["status"]=="open",P); ok("сбор за час",P[0][2]["gather_time"]!=P[0][2]["start_time"]); ok("место создано",any(x[0]=="places" and x[2]["name"]=="Вилла у моря" and x[2]["maps_url"]=="https://maps.app.goo.gl/abc" for x in L)); ok("ведущий",any(x[1]=="set_date_host" and x[2]["u"]=="u4" for x in L)); ok("страница игры",q("()=>!!document.querySelector('.evo-pg[data-kind=mafia]')"))
    def busy():
        q("()=>{const m=__t.ev.list.find(e=>e.status=='open');__t.evMake({game:{kind:'mafia'},day:m.day})}"); w(900); sh("busy"); ok("занятый день","уже есть" in tx(".evk-hs"),tx(".evk-hs")); q("()=>{const d=document.querySelector('.evk-row.days');}"); c("[data-evk=fin]"); w(600); sh("busy_err"); ok("не даёт создать",not q("()=>!!document.querySelector('.evk-fin')")); ok("заметка одна",not q("()=>!!document.querySelector('.evk-er')")); c("[data-evk^='has:']"); w(900); ok("открывает мафию",q("()=>!!document.querySelector('.evo-pg[data-kind=mafia]')&&!document.querySelector('.veil.evk:not(.bye)')"))
        clr(); ERR[0]={"code":"23505","message":"duplicate key value violates unique constraint \"events_day_key\""}; q("()=>__t.evMake({game:{kind:'mafia'}})"); w(800); c("[data-evk=fin]"); w(350); c("[data-evk='send:quiet']"); w(900); sh("busy_srv"); ok("ошибка базы словами","уже есть" in tx(".evk-er"),tx(".evk-er")+tx(".toast"))
    def volley():
        q("()=>__t.evMake({game:{kind:'volley'}})"); w(900); sh("vol"); c("[data-evk=fin]"); w(350); sh("vol_fin"); n=len(LOG); c("[data-evk='send:ann']"); w(3200); L=LOG[n:]; P=[x for x in L if x[0]=="sport_events" and x[1]=="POST"]; ok("волейбол создан",len(P)==1 and P[0][2]["sport"]=="volley",L); sh("vol_ann"); ok("анонс открыт с текстом",q("()=>/^Волейбол в/.test(document.querySelector('#nwText')?.value||'')"),q("()=>document.querySelector('#nwText')?.value")); print(q("()=>document.querySelector('#nwText')?.value")); c("[data-nw=test]"); w(500); I=q("()=>INV.filter(x=>x.action=='broadcast')"); ok("прислать себе",len(I)==1 and I[0]["game"]=="volley" and I[0]["test"] and I[0]["event_id"],I); c("[data-nw=all]"); w(500); sh("vol_all")
    def weekly():
        q("()=>__t.evMake({game:{kind:'foot'}})"); w(900); c("[data-evk=weekly]"); w(150); q("()=>document.querySelector('.evk-body').scrollTo(0,999)"); w(150); sh("wk"); c("[data-evk=fin]"); w(350); sh("wk_fin"); n=len(LOG); c("[data-evk='send:quiet']"); w(3200); L=LOG[n:]; S=[x for x in L if x[0]=="sport_series"]; ok("расписание",len(S)==1 and S[0][2]["sport"]=="foot",L); H=[x for x in L if x[1]=="set_date_host"]; ok("ведущий на все даты",len(H)>=3,len(H)); ok("ранние даты убраны",any(x[0]=="sport_events" and x[1]=="PATCH" and x[2]=={"status":"removed"} for x in L)); sh("wk_done")
    def edit():
        i=q("()=>{const m=__t.ev.list.find(e=>e.status=='open');__t.evMake({game:{kind:'mafia',e:m}});return m.id}"); w(900); sh("edit"); ok("время и место те же",tx(".evk .evp-w").endswith("23:30") and "Раваи" in tx(".evk .evp-a"),tx(".evk .evp-w")+tx(".evk .evp-a")); c("[data-evk='t:20:00']"); w(300); k=q("()=>document.querySelectorAll('.evk-row.days button')[3].dataset.evk"); c(f"[data-evk='{k}']"); w(200); n=len(LOG); c("[data-evk='send:save']"); w(1500); L=[x for x in LOG[n:] if x[1]=="PATCH"]; ok("сохранено",len(L)==1 and L[0][2]["start_time"]=="20:00" and L[0][2]["day"]==k[2:] and i in L[0][3],L); ok("ведущего не трогали",not any(x[1]=="set_date_host" for x in LOG[n:])); ok("подсказка про новое время","новом времени" in tx(".toast"),tx(".toast")); sh("edited")
        clr(); q("()=>{const m=__t.sp.events.find(e=>e.sport=='volley'&&e.day>__t.bkkToday());__t.evMake({game:{kind:'volley',e:m}})}"); w(800); q("()=>document.querySelector('.evk-body').scrollTo(0,999)"); w(150); sh("edit_vol"); c(".evk-ft [data-evk=del]"); w(500); sh("edit_del"); ok("окно удаления",q("()=>!!document.querySelector('[data-hsy]')")); q("()=>[...document.querySelectorAll('.sq-veil')].forEach(x=>x.remove())"); c("[data-evk='tab:more']"); w(200); c("[data-evk='pr:0']"); w(100); c(".evk [data-close]"); w(400); sh("edit_leave"); ok("спросил про выход","без сохранения" in q("()=>document.body.textContent"))
    def guest():
        q("()=>{__t.setGrant(false);__t.setMe({...window.__M.leaderboard[4],canHost:false});__t.evMake()}"); w(900); sh("guest"); c("[data-evk='game:mafia']"); w(500); sh("guest_maf"); ok("гость делает свой ивент",tx(".evk-h > b")=="Свой ивент" and tx(".evk .evp-t")=="Мафия" and q("()=>document.querySelectorAll('.evk-tabs button').length")==4); clr(); q("()=>__t.evMake({game:{kind:'mafia'}})"); w(500); ok("настоящую не даёт",q("()=>!document.querySelector('.evk')") and "ведущий" in tx(".toast"),tx(".toast")); q("()=>{__t.setMe({...window.__M.leaderboard[0],canHost:true});__t.setGrant(true)}")
    def dacha():
        q("()=>{window.__M.so_dacha_set=()=>null;__t.dchSet('danang')}"); w(500); q("()=>__t.evMake()"); w(800); c("[data-evk='game:volley']"); w(500); ok("в Дананге свой ивент",tx(".evk-h > b")=="Свой ивент",tx(".evk-h > b")); sh("danang"); clr(); q("()=>__t.dchSet('phuket')"); w(300)
    for n,f in [("ideas",ideas),("mafia",mafia),("busy",busy),("volley",volley),("weekly",weekly),("edit",edit),("guest",guest),("dacha",dacha)]: step(n,f)
    ims=[Image.open(f).convert("RGB") for f in fs]
    if ims:
        n=8; k=300/ims[0].width; rows=[ims[i:i+n] for i in range(0,len(ims),n)]; hh=int(ims[0].height*k); o=Image.new("RGB",(n*312,len(rows)*(hh+12)),"#777")
        for j,r in enumerate(rows):
            for i,im in enumerate(r): o.paste(im.resize((300,hh),Image.LANCZOS),(i*312,j*(hh+12)))
        o.save(f"{SP}/gmt_{T}.jpg",quality=88); print([re.sub(r".*gmt_\w+?_","",f)[:-4] for f in fs])
    ok("ошибок нет",not errs,errs[:6]); b.close()
print("ПЛОХО:",bad)
