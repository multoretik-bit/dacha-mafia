import sys, json
from hm import *
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,x if not c else "")
W=int(sys.argv[1]); H=844
from PIL import Image as I; I.new("RGB",(900,600),"#FFC533").save(SP+"/nw_t.png")
AN=[{"id":f"a{i}","game":g,"event_id":None,"text":t,"media":i==0,"created_at":"2026-12-2%dT10:00:00Z"%(1-i//3),"edited_at":None,"day":None,"n":166} for i,(g,t) in enumerate([("news","Завтра общий ужин на даче в семь вечера, приносите с собой хорошее настроение\nЕщё строка"),("mafia","Мафия в субботу"),("fm","Новый альбом"),("volley","Волейбол завтра"),("community","Поездка")])]
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); log=[]
    H_={"content-type":"application/json","access-control-allow-origin":"*","access-control-allow-headers":"*"}
    def fn(r):
        if r.request.method=="OPTIONS": return r.fulfill(status=200,headers=H_)
        d=json.loads(r.request.post_data or "{}"); log.append(d); a=d.get("action")
        r.fulfill(status=200,headers=H_,body=json.dumps({"list":AN} if a=="announce_list" else {"sent":166,"total":166,"group":"ok","edited":166,"removed":160,"struck":6}))
    def st(r): log.append({"action":"UP","u":r.request.url[-40:]}); r.fulfill(status=200,headers=H_,body='{"Key":"x"}')
    pg.route("**/functions/v1/**",fn); pg.route("**/storage/v1/**",st)
    def host(grant):
        pg.evaluate("(g)=>{document.querySelectorAll('.veil').forEach(x=>x.remove());__t.setMe({...window.__M.leaderboard[0],canHost:true});__t.setGrant(g);__t.ui3Set(g);__t.go('hub')}",grant); pg.wait_for_timeout(900)
        pg.evaluate("()=>{const e=document.querySelector('[data-u3make],#mkTop,#hubActs [data-ha=own]');e.click()}"); pg.wait_for_timeout(700)
    host(True); pg.screenshot(path=SP+f"/nw_make{W}.png")
    ok("анонс первой кнопкой",pg.evaluate("()=>document.querySelector('.mk2 button').dataset.mk2")=="news"); ok("нет «Анонсы в боте»","Анонсы в боте" not in pg.inner_text(".mk2"))
    pg.click(".mk2-news"); pg.wait_for_timeout(900); ok("окно",pg.is_visible(".nw")); pg.screenshot(path=SP+f"/nw_open{W}.png")
    n=lambda a:[x for x in log if x.get("action")==a]
    print("log",[x.get("action") for x in log])
    ok("3 последних",pg.locator(".nw-row").count()==3); pg.click("[data-nw=more]"); ok("все 5",pg.locator(".nw-row").count()==5)
    pg.click("[data-nw=all]"); ok("пустой не уходит",not n("broadcast") and "Напиши" in pg.inner_text("#nwErr"))
    pg.fill("#nwText","С наступающим, Дача!\n\nЗавтра в семь вечера собираемся на общий ужин. Приходите с друзьями."); pg.set_input_files("#nwFile",SP+"/nw_t.png"); pg.wait_for_timeout(500); ok("картинка видна",pg.is_visible(".nw-pic img"))
    pg.evaluate("()=>document.querySelector('.nw').scrollTop=0"); pg.screenshot(path=SP+f"/nw_fill{W}.png")
    pg.click("[data-nw=test]"); pg.wait_for_timeout(700); d=n("broadcast"); ok("себе",len(d)==1 and d[0]["test"] and d[0]["game"]=="news" and d[0]["photo_url"],d); ok("окно осталось",pg.is_visible(".nw"))
    pg.click("[data-nw=all]"); pg.wait_for_timeout(400); ok("спрашивает",len(n("broadcast"))==1); pg.locator(".veil button",has_text="Отправить").last.click(); pg.wait_for_timeout(800)
    d=n("broadcast"); ok("всем",len(d)==2 and not d[1]["test"],d); ok("картинка один раз",len(n("UP"))==1); ok("закрылось",pg.locator(".nw").count()==0)
    host(True); pg.click(".mk2-news"); pg.wait_for_timeout(700); ok("черновик очищен",pg.input_value("#nwText")=="")
    pg.click("[data-nwed=a0]"); pg.fill("#nwEd","Новый текст"); pg.click("[data-nwsave]"); pg.wait_for_timeout(500); ok("правка",n("announce_edit")[0]["text"]=="Новый текст")
    pg.click("[data-nwrm=a1]"); pg.wait_for_timeout(300); pg.locator(".veil button",has_text="Убрать анонс").first.click(); pg.wait_for_timeout(500); ok("удаление",n("announce_delete")[0]["id"]=="a1")
    ok("нет вылезаний",pg.evaluate("()=>[...document.querySelectorAll('.nw *')].filter(x=>x.getBoundingClientRect().right>innerWidth+1).length")==0)
    host(False); ok("у ведущего без анонса",pg.locator(".mk2").count()==1 and pg.locator(".mk2-news").count()==0); pg.screenshot(path=SP+f"/nw_host{W}.png")
    print("ERRS",errs); b.close()
