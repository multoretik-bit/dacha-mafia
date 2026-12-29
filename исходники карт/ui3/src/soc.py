import sys,io,prof_base,hm,gvsrv
from hm import *
from PIL import Image
W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]; only=sys.argv[4].split(",") if len(sys.argv)>4 else None
hm.boot=gvsrv.boot
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,"" if c else x)
SEED=r"""()=>{const M=window.__M,P=M.leaderboard,id=i=>P[i%P.length].id,now=Date.now(),iso=h=>new Date(now-h*36e5).toISOString(),day=h=>new Date(now-h*36e5+36e5).toISOString().slice(0,10);
const im=(f,w,h)=>({u:'/'+f,t:'img',w,h});let n=0;const mk=(u,h,text,media,data,likes,com)=>({id:'p'+(++n),u:id(u),text,media:media||[],data:data||{},day:day(h),at:iso(h),likes,kinds:{heart:Math.ceil(likes*.6),lol:Math.floor(likes*.3),tomato:likes?1:0},mine:n==1?'heart':null,who:[id(2),id(3),id(4)],com,last:com?{u:id(3),t:'Ждём повтор на следующей неделе'}:null,votes:[3,5,1],vote:n==3?1:null});
window.FEED=[mk(1,.6,'Закат на Промтепе сегодня — просто космос. Кто завтра?',[im('ui3/sea.webp',900,700)],{place:{id:'prom',n:'Мыс Промтеп',la:7.7576,ln:98.3047}},14,3),mk(5,2,'Кто идёт на волейбол?',[],{},4,0),mk(2,5,'Где встречаем закат 31-го?',[],{poll:['Промтеп','Най Харн','Патонг']},9,2),mk(4,26,'Вчерашняя игра была лучшей за месяц, мафия держалась до последней ночи',[im('ui3/mafia.webp',800,800),im('ui3/party.webp',800,800)],{},21,6)];
const cp=o=>JSON.parse(JSON.stringify(o));M.so_feed=a=>a&&a.p_before?[]:cp(FEED.filter(p=>(!a||!a.p_day||p.day==a.p_day)&&(!a||!a.p_user||p.u==a.p_user)&&(!a||!a.p_place||p.data.place?.id==a.p_place)));
M.so_days=()=>{const o={};FEED.forEach(p=>o[p.day]=(o[p.day]||0)+1);return o};M.so_pulse=()=>[{k:'maf',day:day(20),at:iso(20),n:5,city:3,mafia:2,solo:0,u:[id(1),id(2),id(3),id(4),id(5)]},{k:'new',day:day(3),at:iso(3),n:2,u:[id(6),id(7)]},{k:'ach',day:day(22),at:iso(22),u:[id(3)],t:'Самый сонный',i:'',s:''}];
M.so_like=a=>{const p=FEED.find(x=>x.id==a.p_id);p.mine=a.p_kind;return cp(p)};M.so_vote=a=>{const p=FEED.find(x=>x.id==a.p_id);p.vote=a.p_opt;p.votes[a.p_opt]++;return cp(p)};
window.TK=[{id:'c1',u:id(3),t:'Я с вами!',at:iso(1)},{id:'c2',u:id(4),t:'Во сколько выезжаем?',at:iso(.5)}];M.so_talk=()=>cp(TK);M.so_say=a=>{TK.push({id:'c'+TK.length,u:me0,t:a.p_text||a.p_body||Object.values(a)[1],at:iso(0)});return cp(TK)};
M.so_post=a=>{window.POSTED=a.p;const p=mk(0,0,a.p.text,a.p.media,{...(a.p.place?{place:a.p.place}:{}),...(a.p.poll?{poll:a.p.poll}:{})},0,0);p.mine=null;FEED.unshift(p);return cp(p)};
M.so_modes_=()=>({modes:[{id:'m1',u:id(2),title:'Кофейный рывок',kind:'race',cfg:{p:['prom','old','big'],min:5},runs:14,at:iso(40)}],runs:{}});M.so_run=()=>({old:null,top:[]});M.so_routes_=()=>[];M.so_mode_save=()=>'m2';M.so_route_save=()=>'r1';
window.me0=P[0].id;localStorage.clear();__t.setMe({...P[0]});__t.setGrant(true);__t.socSync();__t.SQ.at=0;__t.go('hub')}"""
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and "WebApp" not in m.text and "ERR_" not in m.text and "404" not in m.text else None)
    pg.evaluate(SEED); pg.wait_for_timeout(2500); fs=[]
    q=lambda j:pg.evaluate(j)
    def sh(n,full=False):
        f=f"{SP}/soc_{T}_{n}.png"; pg.screenshot(path=f,full_page=full); fs.append((f,full))
        if q("()=>document.documentElement.scrollWidth>innerWidth"): print("FAIL ширина",n)
    def step(n,fn):
        if only and n not in only: return
        try: fn()
        except Exception as e: print("FAIL",n,str(e)[:260].replace("\n"," "))
        q("()=>document.querySelectorAll('.veil,.sq-view').forEach(x=>x.remove())")
    ok("включена",q("()=>document.documentElement.classList.contains('soc')"))
    def home(): sh("home"); sh("homefull",True); ok("посты",q("()=>document.querySelectorAll('.sq-post').length")>=3); print([x for x in blocks(pg)])
    def month(): pg.click(".sq-all"); pg.wait_for_timeout(500); sh("month"); pg.click(".sq-fold"); pg.wait_for_timeout(300)
    def day(): pg.evaluate("()=>{const L=[...document.querySelectorAll('.sq-strip button')];const i=L.findIndex(x=>x.classList.contains('now'));L[i+1]?.click()}"); pg.wait_for_timeout(900); sh("day",True); pg.evaluate("()=>document.querySelector('.sq-strip [aria-pressed=\"true\"]').click()"); pg.wait_for_timeout(400)
    def react(): pg.evaluate("()=>document.querySelectorAll('.sq-post')[1].querySelector('[data-sqre]').click()"); pg.wait_for_timeout(500); ok("реакция",q("()=>document.querySelectorAll('.sq-post')[1].querySelector('[aria-pressed=\"true\"]')!=null")); pg.evaluate("()=>document.querySelector('[data-sqvote]').click()"); pg.wait_for_timeout(400)
    def talk(): pg.evaluate("()=>document.querySelector('.sq-re .tk').click()"); pg.wait_for_timeout(700); pg.fill(".sq-say input","Беру плед"); pg.click(".sq-say button"); pg.wait_for_timeout(500); ok("комментарий",q("()=>document.querySelector('.sq-talk').innerText.includes('Беру плед')")); sh("talk")
    def comp():
        pg.click(".sq-ask .w"); pg.wait_for_timeout(600); pg.fill(".sq-sh textarea","Собираю компанию на рассвет"); sh("compose")
        pg.evaluate("()=>[...document.querySelectorAll('.sq-sh .sq-tools button')].find(x=>/Опрос|опрос/.test(x.innerText)).click()"); pg.wait_for_timeout(200); I=pg.locator(".sq-pq input"); I.nth(0).fill("Да"); I.nth(1).fill("Нет"); sh("poll"); pg.evaluate("()=>[...document.querySelectorAll('.sq-sh .u3-all')].pop().click()"); pg.wait_for_timeout(1200); ok("пост ушёл",q("()=>window.POSTED&&POSTED.text.includes('рассвет')&&POSTED.poll.length==2")); ok("пост в ленте",q("()=>document.querySelector('#sqFeed').innerText.includes('рассвет')"))
    def more(): pg.evaluate("()=>document.querySelector('[data-sqmore]').click()"); pg.wait_for_timeout(500); sh("more")
    def find(): pg.click("#sqFind"); pg.wait_for_timeout(600); sh("find"); pg.fill(".sq-in input","а"); pg.wait_for_timeout(500); sh("find2")
    def page(): pg.evaluate("()=>__t.go('profile',__t.PEOPLE?.[1]?.id||window.__M.leaderboard[1].id)"); pg.wait_for_timeout(1500); sh("page",True); pg.evaluate("()=>__t.go('profile',me0)"); pg.wait_for_timeout(1500); sh("mypage",True)
    def mapv():
        pg.evaluate("()=>__t.go('map')"); pg.wait_for_timeout(6000); sh("map"); pg.evaluate("()=>document.querySelectorAll('#smTabs button')[1].click()"); pg.wait_for_timeout(1800); sh("map2"); pg.evaluate("()=>document.querySelectorAll('#smTabs button')[2].click()"); pg.wait_for_timeout(1500); sh("map3"); pg.evaluate("()=>document.querySelector('.sm-row > button:nth-child(2)')?.click()"); pg.wait_for_timeout(1800); sh("route")
    def world():
        pg.evaluate("()=>__t.go('wld')"); pg.wait_for_timeout(1500); sh("world"); sh("worldfull",True); pg.evaluate("()=>document.querySelector('.sw-m').click()"); pg.wait_for_timeout(700); sh("mode"); q("()=>document.querySelectorAll('.veil').forEach(x=>x.remove())"); pg.evaluate("()=>document.querySelector('.sw-new').click()"); pg.wait_for_timeout(700); sh("make1"); pg.evaluate("()=>document.querySelector('.sw-ks button').click()"); pg.wait_for_timeout(4500); sh("make2")
    for n,f in [("home",home),("month",month),("day",day),("react",react),("talk",talk),("comp",comp),("more",more),("find",find),("page",page),("map",mapv),("world",world)]: step(n,f)
    ok("ошибок нет",not errs,errs[:8]); b.close()
A=[f for f,l in fs if not l]; c=5
if A:
    w=390; ims=[Image.open(f).convert("RGB") for f in A]; hh=int(w*H/W); s=Image.new("RGB",(c*(w+8),-(-len(ims)//c)*(hh+8)),"#777")
    for i,m in enumerate(ims): s.paste(m.resize((w,hh)),((i%c)*(w+8),(i//c)*(hh+8)))
    s.save(f"{SP}/soc_{T}.jpg",quality=88)
L=[f for f,l in fs if l]
if L:
    ims=[Image.open(f).convert("RGB") for f in L]; ims=[m.resize((390,int(m.height*390/m.width))) for m in ims]; h=min(3000,max(m.height for m in ims)); s=Image.new("RGB",(398*len(ims),h),"#777")
    for i,m in enumerate(ims): s.paste(m,(i*398,0))
    s.save(f"{SP}/soc_{T}_full.jpg",quality=88)
