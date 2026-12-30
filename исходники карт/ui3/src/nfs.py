# «Уведомления» и «Запросы»: python nfs.py W H T [light|full]
import sys,io,json
src=io.open("soc.py",encoding="utf8").read().split("with sync_playwright() as p:")[0]
exec(src)
bad=0
def ok(n,c,x=""):
    global bad
    if not c: bad+=1
    print("OK " if c else "FAIL",n,"" if c else x)
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and "WebApp" not in m.text and "ERR_" not in m.text and "404" not in m.text and "performance warning" not in m.text and "GL Driver" not in m.text else None)
    TX=[{"id":"t1","user_id":"u4","amount":400,"method":"qr","game":None,"event_id":None,"created_at":"2026-12-30T09:10:00Z","purpose":"premium","currency":"THB","note":None,"status":"pending"},{"id":"t2","user_id":"u6","amount":-1500,"method":None,"game":None,"event_id":None,"created_at":"2026-12-30T08:10:00Z","purpose":"withdraw","currency":"THB","note":"Тинькофф 2200 1234 5678 9010","status":"pending"},{"id":"t3","user_id":"u8","amount":500,"method":"cash","game":None,"event_id":None,"created_at":"2026-12-29T18:10:00Z","purpose":"topup","currency":"THB","note":None,"status":"pending"}]
    DONE=[{"id":"d1","user_id":"u5","amount":400,"method":"qr","purpose":"premium","currency":"THB","note":None,"status":"confirmed","decided_at":"2026-12-28T10:00:00Z"},{"id":"d2","user_id":"u9","amount":-700,"method":None,"purpose":"withdraw","currency":"THB","note":"наличные","status":"rejected","decided_at":"2026-12-27T10:00:00Z"}]
    EMP=[False]
    def wt(r):
        u=r.request.url; o=[] if EMP[0] else (TX if "status=eq.pending" in u else DONE)
        r.fulfill(status=200,body=json.dumps(o),headers={"content-type":"application/json","access-control-expose-headers":"content-range","content-range":f"0-{len(o)-1}/{len(o)}"})
    pg.route("**/rest/v1/wallet_tx*",wt)
    _,_,CE=__import__("hm").data("rich")
    import copy
    n=copy.deepcopy(CE[0]); n.update({"id":"cp1","title":"Забег вокруг озера Най Харн","status":"pending","created_by":"u7","description":"Пять километров в лёгком темпе, потом завтрак","csignups":[]}); CE.append(n)
    pg.route("**/rest/v1/cevents*",lambda r:r.fulfill(status=200,body=json.dumps([] if EMP[0] else CE),headers={"content-type":"application/json","access-control-expose-headers":"content-range","content-range":"0-0/1"}))
    pg.evaluate(SEED); pg.evaluate("()=>{__t.setMe({...window.__M.leaderboard[0],canHost:true});__t.setGrant(true);window.INV=[];const f=async(n,o)=>{INV.push(o.body);return{data:{ok:true,sent:12},error:null}};try{__t.sb.functions.invoke=f}catch(e){};if(__t.sb.functions.invoke!==f)Object.defineProperty(__t.sb,'functions',{value:{invoke:f}})}"); pg.wait_for_timeout(2200)
    q=lambda j,*a:pg.evaluate(j,*a); w=pg.wait_for_timeout; fs=[]
    def sh(n):
        f=f"{SP}/nfs_{T}_{n}.png"; pg.screenshot(path=f,full_page=True,timeout=40000); fs.append(f)
        if q("()=>document.documentElement.scrollWidth>innerWidth"): ok("ширина "+n,False)
    try: q("()=>__t.refreshReqCount()")
    except Exception as e: print(e)
    w(600); q("()=>__t.go('hub')"); w(800); print("колокольчик",q("()=>[...document.querySelectorAll('[data-sqb=bell] em')].map(x=>x.textContent)"),"магазин",q("()=>[...document.querySelectorAll('[data-t=\"4\"] em')].map(x=>[x.hidden,x.textContent])"))
    INVS=[{"id":"i1","from_id":"u4","to_id":"u1","what":"⚽ на футбол 1 января в 16:15","status":"pending","reply":None,"created_at":"NOW","answered_at":None,"ev_kind":"sport","ev_id":None,"ev_day":None},{"id":"i2","from_id":"u1","to_id":"u8","what":"☕ на кофе","status":"talk","reply":"Давай через час, я у Ката","created_at":"NOW","answered_at":"NOW","ev_kind":None,"ev_id":None,"ev_day":None},{"id":"i3","from_id":"u1","to_id":"u9","what":"🎲 сыграть в Бункерные","status":"accepted","reply":None,"created_at":"NOW","answered_at":"NOW","ev_kind":None,"ev_id":None,"ev_day":None}]
    import datetime; now=datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"); INVS=json.loads(json.dumps(INVS).replace("NOW",now))
    pg.route("**/rest/v1/world_invites*",lambda r:r.fulfill(status=200,body=json.dumps([] if EMP[0] else INVS),headers={"content-type":"application/json"}))
    me=q("()=>__t.me&&__t.me.id||null"); print("я",me)
    q("()=>__t.go('inbox')"); w(1700); sh("inbox")
    if q("()=>!!document.querySelector('[data-nfinv=i1]')"): pg.click("[data-nfinv=i1]"); w(700); f=f"{SP}/nfs_{T}_inv.png"; pg.screenshot(path=f); fs.append(f); pg.click("[data-close]"); w(300)
    else: ok("приглашение в списке",False,q("()=>document.querySelector('#inboxBox').innerText"))
    q("()=>__t.go('requests')"); w(1800); sh("req")
    exec(io.open("nfs_steps.py",encoding="utf8").read()) if __import__("os").path.exists("nfs_steps.py") else None
    EMP[0]=True; q("()=>__t.go('hub')"); w(300); q("()=>__t.go('requests')"); w(1500); sh("req0"); q("()=>__t.go('inbox')"); w(1000); sh("inbox0")
    ims=[Image.open(f).convert("RGB") for f in fs]; h=min(3000,max(i.height for i in ims)); o=Image.new("RGB",(sum(i.width+16 for i in ims),h),"#777"); x=0
    for i in ims: o.paste(i.crop((0,0,i.width,min(h,i.height))),(x,0)); x+=i.width+16
    k=min(1,2000/o.width); o.resize((int(o.width*k),int(o.height*k)),Image.LANCZOS).save(f"{SP}/nfs_{T}.jpg",quality=88); ok("ошибок нет",not errs,errs[:6]); b.close()
print("ПЛОХО:",bad)
