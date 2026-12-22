from sh import *
import time
from urllib.parse import quote
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,"" if c else x)
with sync_playwright() as p:
    port=serve(); b,A,er=page(p,port,dpr=1); c=A.context; U=f"http://127.0.0.1:{port}/"+quote("исходники карт/world/out/net.html")+"?me="
    A.goto(U+"aaa"); A.wait_for_function("window.ready"); time.sleep(1); ok("новичок видит создание дачника",A.locator(".dw-mk").count()==1); A.click(".dw-mk [data-ok]"); time.sleep(.4); ok("сохранение ушло",A.evaluate("rpcs.includes('dw_save')"))
    B=c.new_page(); B.on("pageerror",lambda e:er.append(str(e))); B.goto(U+"bbb"); B.wait_for_function("window.ready"); time.sleep(1); B.click(".dw-mk [data-ok]"); time.sleep(.5)
    # фоновая вкладка не рисует кадры — двигаем игру вручную
    st="async(n)=>{for(let i=0;i<n;i++){W.g.frame(.033);await new Promise(r=>setTimeout(r,8))}}"
    def run(n=25):
        for _ in range(2): A.evaluate(st,n); B.evaluate(st,n)
    A.evaluate("W.g.goOut('naiharn')"); B.evaluate("W.g.goOut('naiharn');W.g.P.x+=3"); run()
    ok("видят друг друга",A.evaluate("[...W.g.friends.values()].some(f=>f.vis&&f.nick==='Рома')") and B.evaluate("[...W.g.friends.values()].some(f=>f.vis&&f.nick==='Алина')"),A.evaluate("JSON.stringify([...W.g.friends.values()].map(f=>[f.x,f.vis]))"))
    A.evaluate("W.g.clearFoes();W.g.spawn('zz','ring',W.g.P.x+2,W.g.P.z,3)"); B.evaluate("W.g.clearFoes();W.g.spawn('zz','ring',W.g.P.x-1,W.g.P.z,3)"); h=B.evaluate("W.g.en.get('zz').hp"); A.evaluate("W.g.wound(W.g.en.get('zz'),20,W.g.P.x,W.g.P.z)"); time.sleep(.2); ok("урон друга виден",B.evaluate("W.g.en.get('zz').hp")<h)
    B.evaluate("W.g.S.pearl=0"); m=B.evaluate("W.g.S.inv.mango||0"); A.evaluate("W.g.gift([...W.g.friends.values()][0],'mango')"); time.sleep(.2); ok("угощение дошло",B.evaluate("W.g.S.inv.mango||0")==m+1 and A.evaluate("W.g.S.inv.mango||0")==1)
    A.evaluate("W.g.five([...W.g.friends.values()][0])"); time.sleep(.2); ok("дать пять",B.evaluate("W.g.doll.emote")=="five" and A.evaluate("W.g.S.pearl")>0)
    A.evaluate("W.g.S.home=[{k:'gnome',x:3,z:3,r:0}];W.g.dirty();W.g.save(true)"); time.sleep(.3); B.evaluate("W.g.ui.goTo({id:'aaa',nick:'Алина'})"); time.sleep(1.2); run(8); ok("в гостях виден гном",B.evaluate("W.g.visit?.save.home[0].k")=="gnome" and B.evaluate("W.g.scene")=="home"); ok("чужое не забрать",B.evaluate("(()=>{W.g.P.x=4003;W.g.P.z=3;const n=W.g.nearest();return !n||!/Забрать/.test(n.label)})()"))
    A.evaluate("()=>{W.g.clearFoes();const o=W.g.net.ch.send;window.log=[];W.g.net.ch.send=m=>{log.push(m.event+JSON.stringify(m.payload));return o(m)}}"); s=A.evaluate("sent||0"); A.evaluate(st,90); ok("стоя на месте почти молчим",A.evaluate("sent||0")-s<=3,A.evaluate("log"))
    A.evaluate("W.g.S.pearl=777;W.g.dirty();W.close()"); time.sleep(.3); ok("закрылось чисто",A.locator("#dw").count()==0); A.goto(U+"aaa"); A.wait_for_function("window.ready"); ok("прогресс вернулся",A.evaluate("W.g.S.pearl")==777 and A.locator(".dw-mk").count()==0)
    # кнопки пальцем
    time.sleep(1.2); A.bring_to_front(); A.evaluate("W.g.goOut('home');W.g.clearFoes()"); x=A.evaluate("[W.g.P.x,W.g.P.z]"); A.mouse.move(90,700); A.mouse.down(); A.mouse.move(90,650,steps=3); time.sleep(.7); A.mouse.up(); y=A.evaluate("[W.g.P.x,W.g.P.z]"); ok("джойстик ведёт вперёд",y[1]<x[1]-2,(x,y)); A.mouse.move(300,500); w=A.evaluate("W.g.yaw"); A.mouse.down(); A.mouse.move(360,500,steps=3); A.mouse.up(); ok("камера крутится",abs(A.evaluate("W.g.yaw")-w)>.2)
    A.click('[data-a="people"]'); A.click('[data-t="top"]'); time.sleep(.3); ok("рейтинг",A.locator(".dw-rw").count()==1); ok("назад закрывает окно",A.evaluate("W.back()&&!document.querySelector('.dw-sh')"))
    print("ERR",[e for e in er if "404" not in e][:5],A.evaluate("errs")[:3],B.evaluate("errs")[:3]); b.close()
