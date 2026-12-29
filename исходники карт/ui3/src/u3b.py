# поведение: вкладки, назад, «Я буду», твой ход, выключение нового вида, обычный человек
import sys; W=int(sys.argv[1]) if len(sys.argv)>1 else 390; sys.argv=sys.argv[:1]
from hm import *; from datetime import datetime
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,x if not c else "")
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,800)
    n=datetime.utcnow().isoformat()+"Z"; g=lambda i,k,s,t:{"id":i,"kind":k,"a":"u3","b":"u1","players":["u3","u1"],"status":s,"turn":t,"opts":{},"lobby":{},"state":{},"created_at":n,"updated_at":n}
    pg.route("**/rest/v1/world_games*",lambda r:r.fulfill(status=200,body=json.dumps([g("g1","nardy","active","u1")]),headers={"content-type":"application/json"}))
    v=lambda:pg.evaluate("()=>__t.S().view"); cur=lambda:pg.evaluate("()=>document.querySelector('#ui2Tab [aria-current] small')?.textContent||''")
    tabs=lambda:pg.evaluate("()=>[...document.querySelectorAll('#ui2Tab small')].map(x=>x.textContent).join(' ')")
    tap=lambda i:(pg.click(f'#ui2Tab [data-t="{i}"]'),pg.wait_for_timeout(450))
    ok("обычному человеку новые вкладки",tabs()=="Дом Ивенты Игры Дачники Я",tabs())
    pg.evaluate("()=>{__t.setMe({...window.__M.leaderboard[0],canHost:true});__t.setGrant(true);__t.ui3Set(true);__t.renderMeBtn();__t.go('hub')}"); pg.wait_for_timeout(1200)
    ok("новые вкладки",tabs()=="Дом Ивенты Игры Дачники Я",tabs())
    ok("твой ход на главной",pg.evaluate("()=>/Твой ход/.test(document.querySelector('#u3Turn')?.textContent||'')")); ok("бейдж на Играх",pg.evaluate("()=>document.querySelector('#ui2Tab [data-t=\"2\"] em')?.textContent")=="1")
    pg.screenshot(path=f"{SP}/b_hub_{W}.png",full_page=True)
    for i,(vv,nm) in enumerate([("hub","Дом"),("plans","Ивенты"),("online","Игры"),("crew","Дачники"),("profile","Я")]):
        tap(i); ok(f"вкладка {nm}",v()==vv and cur()==nm,(v(),cur())); ok("  стопка пуста",pg.evaluate("()=>__t.navStack.length")==0); ok("  «назад» скрыт",pg.evaluate("()=>{const e=document.querySelector('#goHome');return !e.offsetParent||!e.offsetHeight}"))
    tap(1); pg.click('[data-u3k="mafia"]'); pg.wait_for_timeout(400); ok("мафия из ивентов",v()=="home" and cur()=="Ивенты",(v(),cur())); ok("направление вперёд",pg.evaluate("()=>document.documentElement.dataset.mv")=="fwd")
    pg.click("#goHome"); pg.wait_for_timeout(400); ok("назад в ивенты",v()=="plans",v()); ok("направление назад",pg.evaluate("()=>document.documentElement.dataset.mv")=="back")
    pg.click('[data-u3k="mafia"]'); pg.wait_for_timeout(300); pg.click("#goPlayer"); pg.wait_for_timeout(400); ok("«Моя роль» сразу карта",v()=="card",v()); pg.click("#goHome"); pg.wait_for_timeout(300); ok("назад к мафии",v()=="home",v())
    tap(3); pg.click('#u3Seg [data-s="rat"]'); pg.wait_for_timeout(500); ok("сегмент рейтинг",v()=="ratings" and cur()=="Дачники",(v(),cur())); pg.click('#u3Seg [data-s="map"]'); pg.wait_for_timeout(500); ok("сегмент карта",v()=="crew" and pg.is_visible("#worldBox")); pg.click('#u3Seg [data-s="list"]'); pg.wait_for_timeout(300); ok("сегмент люди",pg.is_visible("#crewListBox"))
    tap(2); pg.click('[data-u3g="nardy"]'); pg.wait_for_timeout(300); ok("карточка игры",pg.is_visible(".u3-gs")); pg.click(".u3-gs [data-i='1']"); pg.wait_for_timeout(500); ok("нарды с ботом: спросил или открыл",pg.evaluate("()=>!!document.querySelector('.veil')||__t.S().view==='game'")); pg.evaluate("()=>document.querySelectorAll('.veil').forEach(x=>x.remove())")
    ok("мои партии сверху",pg.evaluate("()=>{const a=document.querySelector('#hubOnline > .ticket'),b=document.querySelector('.u3-games');return !a||!b||__t.S().view!=='online'||a.getBoundingClientRect().top<b.getBoundingClientRect().top}")); 
    pg.evaluate("()=>__t.go('online')"); pg.wait_for_timeout(700); pg.screenshot(path=f"{SP}/b_games_{W}.png",full_page=True)
    tap(4); pg.wait_for_timeout(900); ok("планы и блок ведущего",pg.evaluate("()=>/Мои планы/.test(u3Me.textContent)&&/Ведущему/.test(u3Me.textContent)"))
    for a,vv in [("go:host","host"),("go:events","events"),("go:requests","requests"),("go:fm","fm"),("org:volley","sportorg"),("org:bunker","shron")]:
        pg.evaluate("()=>__t.go('profile','u1')"); pg.wait_for_timeout(700); pg.click(f'[data-u3="{a}"]'); pg.wait_for_timeout(400); ok("ведущему "+a,v()==vv,v())
    pg.evaluate("()=>__t.go('profile','u3')"); pg.wait_for_timeout(700); ok("у чужого нет моего блока",pg.evaluate("()=>!document.querySelector('#u3Me')")); ok("паспорт подписан",pg.evaluate("()=>document.querySelector('#pfCor').textContent.trim()")=="Паспорт")
    tap(4); pg.wait_for_timeout(900); pg.click('#pfDock [data-a="set"]'); pg.wait_for_timeout(300); ok("переключателя вида больше нет",pg.locator('[data-us="ui3"]').count()==0)
    pg.evaluate("()=>{document.querySelectorAll('.veil').forEach(x=>x.remove());__t.setGrant(false);__t.renderMeBtn();__t.go('plans')}"); pg.wait_for_timeout(600); ok("обычный дачник видит новый вид",pg.evaluate("()=>document.documentElement.classList.contains('ui3')") and v()=="plans" and tabs()=="Дом Ивенты Игры Дачники Я",tabs())

    print("ERRS",errs); b.close()
