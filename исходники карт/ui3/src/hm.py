import sys, json, prof_base
from prof_base import *
from datetime import datetime, timedelta, timezone
NM=["Тигран","Матвей","Алина","Рома","Катя","Лёша","Соня","Игорь","Марина","Паша","Вика","Артур","Нина","Гоша","Юля","Стас","Оля","Кирилл"]
P=[{"id":f"u{i+1}","nick":n,"tg_username":f"nick{i}","tg_photo":None,"games":30-i,"wins":14-i//2,"hosted":0,"is_host":i==1} for i,n in enumerate(NM)]
prof_base.PEOPLE[:]=P
now=datetime.now(timezone.utc)+timedelta(hours=7)
D=lambda n:(now+timedelta(days=n)).strftime("%Y-%m-%d")
def su(ids,role="player"): return [{"user_id":f"u{i}","created_at":f"2026-12-1{k%6}T0{k%10}:00:00Z","role":role,"plus":0,"profiles":P[i-1]} for k,i in enumerate(ids)]
PL=lambda n:{"id":"p"+n[:2],"name":n,"maps_url":"https://maps.app.goo.gl/x"}
def data(mode):
    maf=[{"id":"m1","day":D(0),"gather_time":"19:30:00","start_time":"23:30:00","price":100,"note":None,"status":"open","place_id":"p1","pl":PL("Дача, Раваи"),"signups":su([3,4,5,6,7,8,9,10,11,12])+su([2],"host")}]
    sp=[{"id":f"s{k}","sport":s,"day":D(d),"start_time":t,"place":pl,"price":pr,"status":"open","created_by":"u2","note":None,"place_id":None,"series_id":"x","sport_signups":su(w),"sport_results":[]} for k,(s,d,t,pl,pr,w) in enumerate([("volley",1,"19:00:00","VBL Beach Volleyball Stadium",250,[4,6,8]),("volley",3,"08:00:00","Naiharn",150,[3,9]),("volley",6,"16:30:00",None,100,[]),("volley",8,"19:00:00",None,250,[])])]
    ce=[]
    if mode=="empty": maf=[]
    if mode=="none": maf=[];sp=[]
    if mode=="rich":
        maf[0]["signups"]+=su([1])
        sp.append({**sp[0],"id":"s9","sport":"foot","day":D(0),"start_time":"17:15:00","place":"Rawai Pitch","sport_signups":su([5,6,7])})
        ce=[{"id":"c1","title":"Шахматы и чай","emoji":"♟️","description":"","day":D(2),"start_time":"18:00:00","weekly":False,"place_id":None,"place":"Наш двор","pl":None,"price":0,"status":"approved","created_by":"u3","created_at":"2026-12-10T00:00:00Z","links":[],"kind":"event","csignups":[{"day":D(2),"user_id":"u5","created_at":"2026-12-10T00:00:00Z"}],"ctrip":[]},
            {"id":"c2","title":"Поездка на острова","emoji":"🏝️","description":"","day":D(4),"start_time":"08:00:00","weekly":False,"place_id":None,"place":"Чалонг","pl":None,"price":900,"status":"approved","created_by":"u4","created_at":"2026-12-10T00:00:00Z","links":[],"kind":"trip","csignups":[{"day":D(4),"user_id":"u6","created_at":"2026-12-10T00:00:00Z"}],"ctrip":[]}]
    return maf,sp,ce
def launch(p,mode="real",w=390,h=844):
    maf,sp,ce=data(mode); b,pg,errs=boot(p,w,h)
    F=lambda o:(lambda r:r.fulfill(status=200,body=json.dumps(o),headers={"content-type":"application/json"}))
    pg.route("**/rest/v1/events*",F(maf)); pg.route("**/rest/v1/sport_events*",F(sp)); pg.route("**/rest/v1/cevents*",F(ce))
    pg.route("**/rest/v1/ny_going*",F([{"user_id":f"u{i}","created_at":"2026-12-14T00:00:00Z","profiles":P[i-1]} for i in range(3,9)]))
    pg.add_style_tag(content=".u2-geo,.ny-pop{display:none!important}")
    pg.evaluate("(P)=>{window.__M={leaderboard:P,social_on:false,coin_my:{balance:1640,tomatoes:12,owned:[],world:{today:60,cap:200}}}; window.__t.go('hub')}",P); pg.wait_for_timeout(3500); clean(pg)
    return b,pg,errs
def blocks(pg): return pg.evaluate("()=>[...document.querySelectorAll('#vHub > *')].filter(x=>x.offsetHeight).map(x=>[x.id||x.className, Math.round(x.getBoundingClientRect().top+scrollY), x.offsetHeight])")
