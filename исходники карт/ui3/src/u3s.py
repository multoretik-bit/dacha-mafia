import sys; from hm import *
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,x if not c else "")
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",390,844); log=[]
    def h(r):
        if r.request.method!="GET" or "/rpc/" in r.request.url: log.append((r.request.method,r.request.url.split("/v1/")[1][:70],(r.request.post_data or "")[:120]))
        r.fulfill(status=200,body="[]" if r.request.method!="GET" else "[]",headers={"content-type":"application/json"})
    for t in ("signups*","sport_signups*","csignups*","rpc/host_signup*","rpc/host_debt*","rpc/pay_receive*","rpc/pay_decide*"): pg.route("**/rest/v1/"+t,h)
    pg.evaluate("()=>{__t.setMe({...window.__M.leaderboard[0],canHost:true});__t.setGrant(true);__t.ui3Set(true);__t.go('hub')}"); pg.wait_for_timeout(1500)
    same=pg.evaluate("""async()=>{const q=()=>[...document.querySelectorAll('#weekList .u3s,#hubSoon .u3s')],a=q();for(let i=0;i<6;i++){__t.go('hub');await new Promise(r=>setTimeout(r,250))}const b=q();return [a.length,a.every((x,i)=>x===b[i])]}"""); ok("наклейки не пересоздаются",same[0]>2 and same[1],same)
    pg.click("#u3Cup"); pg.wait_for_timeout(400); ok("кубок -> рейтинг",pg.evaluate("()=>__t.S().view")=="ratings")
    def veil(): 
        pg.wait_for_timeout(350); n=pg.locator(".veil:visible").count(); return n>0
    def shut(): pg.evaluate("()=>document.querySelectorAll('.veil').forEach(x=>x.remove())")
    def go(js): pg.evaluate("()=>"+js); pg.wait_for_timeout(800)
    def act(n,sel,table):
        k=len(log); pg.click(sel+":visible"); pg.wait_for_timeout(500); ok(n,any(table in x[1] for x in log[k:]),log[k:])
    go("__t.go('sportlist','volley')"); act("волейбол «Я буду»",".u3-pg .u3-yes","sport_signups"); go("__t.go('sportlist','volley')"); act("волейбол «Я веду»",".u3-pg [data-role=host]","sport_signups"); ok("  роль ведущего",'"host"' in log[-1][2],log[-1])
    go("__t.go('sportlist','volley')"); pg.click(".u3-got:visible"); pg.wait_for_timeout(500); ok("«Получил»",pg.evaluate("()=>[...document.querySelectorAll('.toast,#toast,.toasts')].some(x=>/Записал оплату/.test(x.innerText))"))
    go("__t.go('sportlist','volley')"); pg.click(".u3-dots >> nth=1"); pg.wait_for_timeout(200); ok("меню «ещё» открылось",pg.is_visible(".u3-pr.open .u3-prm")); pg.screenshot(path=SP+"/s_menu.png"); pg.click(".u3-pr.open .red"); ok("убрать спрашивает",veil()); shut()
    pg.click("[data-orged]"); ok("изменить открывает окно",veil()); shut(); pg.click("[data-orgdel]"); ok("удалить спрашивает",veil()); shut()
    pg.click(".u3-post [data-evcall]:visible"); pg.wait_for_timeout(500); ok("позвать открывает список",veil()); shut()
    pg.click(".u3-prn:visible >> nth=0"); pg.wait_for_timeout(400); ok("имя -> профиль",pg.evaluate("()=>__t.S().view")=="profile")
    go("__t.go('sport','volley')"); act("страница волейбола «Я буду»","#spNext .u3-yes","sport_signups"); go("__t.go('sport','volley')"); pg.click("#spNext .u3-po"); pg.wait_for_timeout(400); ok("кто идёт -> запись",pg.evaluate("()=>__t.S().view")=="sportlist")
    go("__t.go('events')"); pg.click(".u3-in button:visible"); ok("мафия «Не смогу» спрашивает",veil()); shut(); pg.click("[data-plus]:visible"); ok("приду не один",veil()); shut(); pg.click(".pay-btn:visible"); ok("оплата открывается",veil() or pg.evaluate("()=>__t.S().view")!="events"); shut()
    go("__t.go('home')"); pg.click("#homeEvent .u3-in button"); ok("страница мафии «Не смогу»",veil()); shut()
    go("__t.go('cevent','c1')"); act("ивент дачников «Я буду»",".u3-yes","csignups")
    print("ERRS",errs); b.close()
