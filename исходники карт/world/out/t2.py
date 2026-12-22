from sh import *
import time,sys
M=sys.argv[1]
def grid(n,cols=5):
    from PIL import Image
    I=[Image.open(O+f"/{M}{i}.png").resize((390,844)) for i in range(n)]; o=Image.new("RGB",(390*n,844)); [o.paste(x,(i*390,0)) for i,x in enumerate(I)]; o.save(O+f"/{M}.png")
with sync_playwright() as p:
    port=serve(); b,pg,er=page(p,port,q="?new=1" if M=="mk" else ""); pg.wait_for_function("window.ready",timeout=40000); time.sleep(1.2); n=0
    def S(t=0.3):
        global n; time.sleep(t); pg.screenshot(path=O+f"/{M}{n}.png"); n+=1
    E=pg.evaluate
    if M=="mk":
        S(); pg.click("[data-r]"); S(); pg.click("[data-r]"); pg.click('[data-k="h"][data-v="6"]'); S(); pg.click(".dw-mk [data-ok]"); S(1.5); E("W.g.emote('dance')"); S(.8)
    if M=="ci":
        for q in ["old","patong","cafe","airport","falls"]: E(f"W.g.travel('{q}')"); S(1.6)
    if M=="fi":
        E("W.g.goOut('naiharn');W.g.S.hp=9999;"); time.sleep(.3)
        E("""()=>{const g=W.g,P=g.P;['dacha','tour','ring','party','mafia','bike'].forEach((k,i)=>{const a=-1.2+i*.48;const e=g.spawn('t'+i,k,P.x-Math.sin(a)*5.2,P.z-Math.cos(a)*5.2,2);e.r=a;e.cd=9;e.born=1});g.P.r=Math.PI}"""); S(.35)
        E("W.g.equip('broom');W.g.S.own.broom=1;W.g.fire=1"); S(.45); S(1); E("W.g.fire=0;W.g.clearFoes();W.g.S.own.coco=1;W.g.equip('coco')"); S(.2)
        E("W.g.S.scooter=1;W.g.ride=true;W.g.combat=0;W.g.joy.y=-1"); S(1.5)
    if M=="bo":
        for i,(k,a) in enumerate([("crab","chalong"),("don","cafe"),("dj","patong"),("king","jungle")]):
            E(f"()=>{{const g=W.g;g.goOut('{a}');const q=g.arena['{k}'];g.P.x=q.x+1;g.P.z=q.z+9;g.snap=1;g.S.lv=20;g.S.hp=9999;g.populate()}}"); S(1.6)
        S(2.5)
    if M=="ui":
        E("()=>{const g=W.g;for(const k of ['wood','leaf','bamboo','stone','shell','cloth','scrap','slime','coconut','padthai','tom'])g.S.inv[k]=9;for(const k of ['chair','duck','gnome','globe','tree','sofa','t_crab'])g.S.inv[k]=1;g.S.lv=6;g.S.pearl=420;W.g.ui.bag('deco')}"); S(); E("W.g.ui.craft()"); S(); E("W.g.S.seen.old=1;W.g.ui.map(true)"); S(); E("W.g.ui.npc(W.g.npcs[0])"); S(); E("W.g.ui.shop(W.g.npcs[1])"); S()
    if M=="u2":
        E("()=>{const g=W.g;g.S.house=3;g.S.home=[['chair',-6,3],['duck',6,2],['gnome',-3,2],['globe',4,6],['tree',-8,-1],['sofa',7,-3],['pool',-7,8],['mafia',8,8],['flag',-3,9]].map(([k,x,z])=>({k,x,z,r:0}));g.goHome();g.P.z=11;g.yaw=0}"); S(1.2); E("W.g.S.inv.lamp=1;W.g.place('lamp')"); S(.4); E("W.g.placeOk();W.g.ui.house()"); S(); E("W.g.ui.menu()"); S(); E("W.g.ui.person(W.g.locals[0])"); S()
    if M=="ns":
        E("W.g.w.tod=()=>.8;W.g.travel('patong')"); S(1.6); E("W.g.w.tod=()=>.66;W.g.travel('promthep')"); S(1.6); E("W.g.w.tod=()=>.3;W.g.travel('karon');"); S(1.6); E("()=>{const g=W.g;g.goOut('home');const c=W.g.ui.goal();const k=g.w.constructor;}"); E("()=>{const g=W.g;const c=g.S.story;g.S.story=6;const q=g.ui.goal();g.P.x=q.x;g.P.z=q.z+3;g.snap=1;g.startCamp(q)}"); S(2.6); E("W.g.S.hp=1;W.g.P.inv=0;W.g.hurt(50,0,0)"); S(1.6)
    print(M,"FPS",E("(async()=>{let n=0,t=performance.now();await new Promise(r=>{const f=()=>{n++;performance.now()-t>700?r():requestAnimationFrame(f)};f()});const i=W.g.w.r.info.render;return [Math.round(n/.7),i.calls,i.triangles]})()"),"ERR",[e for e in er if "404" not in e][:4],E("errs")[:3]); b.close()
grid(n)
