import sys, json; from hm import *
# hst.py TAG W : пульт ведущего — выбор, список идущих игр, ночь, день, раздача
TAG=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 390; H=int(sys.argv[3]) if len(sys.argv)>3 else 844; UI3=(sys.argv[4]!="old") if len(sys.argv)>4 else True
R=[("don","Дон мафии","mafia"),("maf","Мафия","mafia"),("maf","Мафия","mafia"),("kom","Комиссар","city"),("doc","Доктор","city"),("kur","Любовница","city"),("man","Маньяк","solo")]+[("civ","Мирный житель","city")]*4
seats=[{"id":f"st{i+1}","game_id":"g1","seat":i+1,"user_id":f"u{i+3}","guest_name":None,"role_id":r[0],"role_name":r[1],"team":r[2],"alive":i not in(8,),"fouls":[0,1,3,0,2,0,0,0,0,0,0][i],"seen_at":None if i in (4,9) else "2026-12-22T14:00:00Z","died_round":1 if i==8 else None,"died_how":"night" if i==8 else None,"profiles":{"nick":P[i+2]["nick"],"tg_username":f"nick{i}"}} for i,r in enumerate(R)]
LG=[{"id":"g1","created_at":"2026-12-22T14:20:00Z","round":2,"phase":"day","host_id":"u1","status":"live","profiles":{"nick":"Тигран"},"seats":[{"count":11}]},{"id":"g2","created_at":"2026-12-21T16:05:00Z","round":0,"phase":"setup","host_id":"u2","status":"live","profiles":{"nick":"Матвей Константинопольский"},"seats":[{"count":8}]}]
G={"phase":"setup","round":0}
def h(r):
    u=r.request.url; one="vnd.pgrst.object" in (r.request.headers.get("accept") or "") or "id=eq.g" in u
    if r.request.method!="GET": return r.fulfill(status=200,body="[]",headers={"content-type":"application/json"})
    r.fulfill(status=200,body=json.dumps(({**LG[0],**G}) if one else LG),headers={"content-type":"application/json"})
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H)
    pg.route("**/rest/v1/games*",h); pg.route("**/rest/v1/seats*",lambda r:r.fulfill(status=200,body=json.dumps(seats) if r.request.method=="GET" else "[]",headers={"content-type":"application/json"}))
    pg.evaluate("(u)=>{__t.setMe({...window.__M.leaderboard[0],canHost:true,is_host:true});__t.setGrant(u);__t.ui3Set(u)}",UI3)
    def snap(n):
        pg.wait_for_timeout(900); pg.evaluate("()=>document.querySelectorAll('.toast.show').forEach(x=>0)")
        of=pg.evaluate("()=>document.documentElement.scrollWidth-innerWidth"); full=pg.evaluate("()=>document.documentElement.scrollHeight"); pg.screenshot(path=f"{SP}/h_{TAG}_{n}.png",full_page=True); print(n,full,"OVERFLOW" if of>0 else "")
    pg.evaluate("()=>{const s=__t.S();s.on.gameId=null;s.on.lineup=[];s.on.phase='pick';__t.go('host')}"); pg.wait_for_timeout(1500); snap("pick")
    pg.evaluate("()=>{const s=__t.S();s.on.lineup=[];s.on.touched=Date.now();__t.go('hub');__t.go('host')}"); snap("pick0")
    pg.evaluate("()=>{const s=__t.S();s.on.lineup=[2,5,7,9,11,13].map(i=>({u:'u'+i}));s.on.lineup.push({g:'Гость Витя'});__t.go('hub');__t.go('host')}"); snap("pickm"); pg.click("#pickNext"); pg.wait_for_timeout(300); snap("roles")
    for ph,rd in (("setup",0),("night",2),("day",2)):
        G.update(phase=ph,round=rd)
        pg.evaluate("()=>{__t.go('hub')}"); pg.wait_for_timeout(200)
        pg.evaluate("()=>{const s=__t.S();s.on.gameId='g1';s.on.phase='live';__t.go('host')}"); pg.wait_for_timeout(700); snap(ph)
    pg.evaluate("()=>{__t.go('hub')}"); pg.wait_for_timeout(700); pg.screenshot(path=f"{SP}/h_{TAG}_hub.png"); pg.evaluate("()=>{__t.go('home')}"); snap("home")
    print("ERRS",errs); b.close()
