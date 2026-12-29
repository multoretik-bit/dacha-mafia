import sys,io,prof_base,hm,gvsrv
from hm import *
from PIL import Image
W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]; only=sys.argv[4].split(",") if len(sys.argv)>4 else None
hm.boot=gvsrv.boot
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,"" if c else x)
SEED=r"""()=>{const M=window.__M,P=M.leaderboard,id=i=>P[i%P.length].id,now=Date.now(),iso=h=>new Date(now-h*36e5).toISOString(),day=h=>new Date(now-h*36e5+36e5).toISOString().slice(0,10);
const im=(f,w,h)=>({u:'/'+f,t:'img',w,h});let n=0;const mk=(u,h,text,media,data,likes,com)=>({id:'p'+(++n),u:id(u),text,media:media||[],data:data||{},day:day(h),at:iso(h),likes,kinds:{heart:Math.ceil(likes*.6),lol:Math.floor(likes*.3),tomato:likes?1:0},mine:n==1?'heart':null,who:[id(2),id(3),id(4)],com,last:com?{u:id(3),t:'Ждём повтор на следующей неделе'}:null,votes:[3,5,1],vote:n==3?1:null});
window.FEED=[mk(1,.6,'Закат на Промтепе сегодня — просто космос. Кто завтра?',[im('ui3/sea.webp',900,700)],{place:{id:'prom',n:'Мыс Промтеп',la:7.7576,ln:98.3047}},14,3),mk(5,2,'Кто идёт на волейбол?',[],{},4,0),mk(2,5,'Где встречаем закат 31-го?',[],{poll:['Промтеп','Най Харн','Патонг']},9,2),mk(4,26,'Вчерашняя игра была лучшей за месяц, мафия держалась до последней ночи',[im('ui3/mafia.webp',800,800),im('ui3/party.webp',800,800)],{},21,6)];
const cp=o=>JSON.parse(JSON.stringify(o));M.so_feed=a=>cp(FEED.filter(p=>(!a||!a.p_before||p.at<a.p_before)&&(!a||!a.p_day||p.day==a.p_day)&&(!a||!a.p_user||p.u==a.p_user)&&(!a||!a.p_place||p.data.place?.id==a.p_place)));
M.so_days=()=>{const o={};FEED.forEach(p=>o[p.day]=(o[p.day]||0)+1);return o};M.so_pulse=()=>[{k:'maf',day:day(20),at:iso(20),n:5,city:3,mafia:2,solo:0,u:[id(1),id(2),id(3),id(4),id(5)]},{k:'new',day:day(3),at:iso(3),n:2,u:[id(6),id(7)]},{k:'ach',day:day(22),at:iso(22),u:[id(3)],t:'Самый сонный',i:'',s:''}];
M.so_like=a=>{const p=FEED.find(x=>x.id==a.p_id);p.mine=a.p_kind;return cp(p)};M.so_vote=a=>{const p=FEED.find(x=>x.id==a.p_id);p.vote=a.p_opt;p.votes[a.p_opt]++;return cp(p)};
window.TK=[{id:'c1',u:id(3),t:'Я с вами!',at:iso(1)},{id:'c2',u:id(4),t:'Во сколько выезжаем?',at:iso(.5)}];M.so_talk=()=>cp(TK);M.so_say=a=>{TK.push({id:'c'+TK.length,u:me0,t:a.p_text||a.p_body||Object.values(a)[1],at:iso(0)});return cp(TK)};
M.so_post=a=>{window.POSTED=a.p;const p=mk(0,0,a.p.text,a.p.media,{...(a.p.place?{place:a.p.place}:{}),...(a.p.poll?{poll:a.p.poll}:{})},0,0);p.mine=null;FEED.unshift(p);return cp(p)};
M.so_modes_=()=>({modes:[{id:'m1',u:id(2),title:'Кофейный рывок',kind:'race',cfg:{p:['promthep','view','naiharn']},runs:14,at:iso(40)}],runs:{}});M.so_run=()=>({old:null,top:[]});M.so_routes_=()=>[];M.so_mode_save=()=>'m2';M.so_route_save=()=>'r1';
window.me0=P[0].id;
{const off=P.slice(0,24).map((p,i)=>({u:p.id,p:900-i*35,n:12-(i>>1),w:Math.max(0,20-i),h:i%5==0?3:0})),on=P.slice(0,12).reverse().map((p,i)=>({u:p.id,p:520-i*40,c:400-i*30,n:i%3?0:4}));const t=off.splice(0,1)[0];t.p=off[15].p+3;off.splice(15,0,t);window.GOT={};
M.so_rank=a=>a&&a.p_m&&a.p_m<new Date(Date.now()+36e5).toISOString().slice(0,8)+'01'?{m:a.p_m,now:false,left:0,off:cp(off),on:cp(on),me:{off:16,on:12,sum:771},prize:[],steps:[]}:({m:new Date(Date.now()+36e5).toISOString().slice(0,8)+'01',now:true,left:177841,off:cp(off),on:cp(on),me:{off:16,on:12,sum:771},prize:[500,300,200,100,100,50,50,50,50,50],steps:[[100,20],[300,50],[700,100],[1500,200],[3000,400]].map(([n,c])=>({n,c,got:!!GOT[n]}))});M.so_claim=a=>{(window.CLAIM??=[]).push(a.p_n);GOT[a.p_n]=1;return M.so_rank()};
const V='bike:60 monkey:120 cub:140 trol:150 scooter:200 click:220 grab:240 osa:280 swan:300 wc:330 tub:350 pcx:380 sofa:420 jetski:450 tuktuk:450 banana:500 flam:600 buggy:700 boat:800 jeep:800 van:1100 samurai:1600 bus:2200 tank:2500 plane:3000 limo:3500 ufo:5000 w_club:15 w_slap:20 w_broom:30 w_pan:50 w_disc:60 w_bat:110 w_pine:120 w_durian:160 w_katana:500 w_guitar:700 w_gold:2000'.split(' ').map(x=>x.split(':')),PR={};V.forEach(([k,p])=>PR['veh_'+k]=+p);Object.assign(PR,{cover_sea:200,cover_sunset:250,cover_jungle:250,cover_blue:300,cover_night:400,cover_market:450,cover_ny:500,cover_gold:1500,frame_palm:300,frame_mango:350,frame_sunset:450,frame_dacha:700,frame_pearl:900,frame_tiger:1000,title_beach:200,title_bbq:250,title_owl:250,title_moto:300,title_jungle:300,title_volley:400,title_soulp:450,title_legend:2000,premium:6000,tomato5:30,tomato10:55,tomato30:150,snow5:20,snow15:50,snow50:140,perk_noads:500,perk_look:500,frame_gold:400,frame_fire:600,frame_ice:600,frame_neon:800,frame_noir:800,frame_rainbow:1200,title_don:500,title_sheriff:400,title_king:700,title_luck:300});M.so_who=()=>window.CAME?[]:[{id:'c9',day:day(20),title:'Шахматы и чай',u:[id(1),id(2),id(3),id(4)]}];M.so_came=a=>{window.CAME=a;return []};
window.OWN=['veh_scooter','frame_gold'];window.COV={};M.so_shop=()=>cp({prices:PR,own:OWN,covers:COV});M.so_buy=a=>{window.BUY=a.p_item;OWN.push(a.p_item);if(/^cover/.test(a.p_item))COV[me0]=a.p_item;const f=M.coin_my;return cp(typeof f=='function'?f({}):f)};M.so_put=()=>null}localStorage.clear();__t.setMe({...P[0]});__t.setGrant(true);__t.socSync();__t.SQ.at=0;__t.go('hub')}"""
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg.on("console",lambda m:errs.append(m.text[:240]) if m.type in("error","warning") and "WebApp" not in m.text and "ERR_" not in m.text and "404" not in m.text else None)
    pg.evaluate(SEED); pg.wait_for_timeout(2500); fs=[]
    q=lambda j:pg.evaluate(j)
    def sh(n,full=False):
        f=f"{SP}/soc_{T}_{n}.png"; pg.screenshot(path=f,full_page=full,timeout=40000); fs.append((f,full))
        if q("()=>document.documentElement.scrollWidth>innerWidth"): print("FAIL ширина",n)
    def step(n,fn):
        if only and n not in only: return
        try: fn()
        except Exception as e: print("FAIL",n,str(e)[:260].replace("\n"," "))
        q("()=>document.querySelectorAll('.veil,.sq-view').forEach(x=>x.remove())")
    ok("включена",q("()=>document.documentElement.classList.contains('soc')"))
    J=lambda s:pg.evaluate("()=>{"+s+"}")
    def rm(): q("()=>document.querySelectorAll('.veil,.sq-view').forEach(x=>x.remove())")
    def home(): sh("home"); ok("кто был",q("()=>/Кто был/.test(document.querySelector('#sqNext').innerText)")); J("[...document.querySelectorAll('#sqNext button')].find(x=>x.innerText.trim()=='Готово').click()"); pg.wait_for_timeout(700); ok("отметка ушла",q("()=>window.CAME&&CAME.p_u.length==4")); sh("home2"); sh("homefull",True); ok("посты",q("()=>document.querySelectorAll('.sq-post').length")>=3); ok("главный ивент",q("()=>!!document.querySelector('#sqNext .u3-post')")); ok("нет ответов",q("()=>!document.querySelector('.sq-re .tk')"))
    def story():
        J("document.querySelector('#sqRings [data-sqst]').click()"); pg.wait_for_timeout(700); sh("story"); n=q("()=>document.querySelectorAll('.st-p i').length")
        for k in range(n-1): pg.mouse.click(W-20,H*.3); pg.wait_for_timeout(120)
        pg.wait_for_timeout(500); sh("story2"); pg.mouse.click(W-20,H*.3); pg.wait_for_timeout(300); ok("история закрылась",q("()=>!document.querySelector('.sq-story')"))
    def cal(): J("document.querySelector('[data-sqcal]').click()"); pg.wait_for_timeout(900); sh("cal")
    def wallet(): J("document.querySelector('#sqBarH .sq-w').click()"); pg.wait_for_timeout(1500); sh("wallet"); J("document.querySelector('[data-wl=goal]').click()"); pg.wait_for_timeout(500); sh("goal"); rm(); pg.evaluate("()=>__t.go('hub')"); pg.wait_for_timeout(400)
    def react(): J("document.querySelectorAll('.sq-post')[1].querySelector('[data-sqre]').click()"); pg.wait_for_timeout(500); ok("реакция",q("()=>document.querySelectorAll('.sq-post')[1].querySelector('[aria-pressed=\"true\"]')!=null")); J("document.querySelector('[data-sqvote]').click()"); pg.wait_for_timeout(400)
    def comp():
        J("document.querySelector('#sqRings [data-sqnew]').click()"); pg.wait_for_timeout(600); pg.fill(".sq-sh textarea","Собираю компанию на рассвет"); sh("compose")
        J("[...document.querySelectorAll('.sq-sh .sq-tools button')].find(x=>/Опрос/.test(x.innerText)).click()"); pg.wait_for_timeout(200); I=pg.locator(".sq-pq input"); I.nth(0).fill("Да"); I.nth(1).fill("Нет"); J("[...document.querySelectorAll('.sq-sh .u3-all')].pop().click()"); pg.wait_for_timeout(1200); ok("пост ушёл",q("()=>window.POSTED&&POSTED.text.includes('рассвет')&&POSTED.poll.length==2")); ok("пост в ленте",q("()=>document.querySelector('#sqFeed').innerText.includes('рассвет')"))
    def find(): J("document.querySelector('[data-sqb=find]').click()"); pg.wait_for_timeout(600); sh("find"); pg.fill(".sq-in input","а"); pg.wait_for_timeout(500); sh("find2")
    def page():
        pg.evaluate("()=>__t.go('profile',window.__M.leaderboard[1].id)"); pg.wait_for_timeout(1500); sh("page"); pg.evaluate("()=>__t.go('profile',me0)"); pg.wait_for_timeout(1500); sh("mypage")
        for k in ("plans","more"): J(f"document.querySelector('[data-seg={k}]').click()"); pg.wait_for_timeout(500); sh(k,True)
    def empty(): J("FEED.length=0;__t.SQ.feed=[];__t.SQ.at=0;__t.go('crew');__t.go('hub')"); pg.wait_for_timeout(1500); sh("empty",True)
    def rank():
        pg.evaluate("()=>__t.go('rank')"); pg.wait_for_timeout(1300); sh("rank"); sh("rankfull",True); J("document.querySelector('[data-rk=\"t:on\"]').click()"); pg.wait_for_timeout(400); sh("rankon"); J("document.querySelector('[data-rk=get]').click()"); pg.wait_for_timeout(500); sh("rain"); pg.wait_for_timeout(1000); ok("копилка",q("()=>window.CLAIM&&CLAIM.join()=='100,300,700'"),q("()=>String(window.CLAIM)"))
    def shop():
        pg.evaluate("()=>__t.go('shop')"); pg.wait_for_timeout(1500); sh("shop"); sh("shopfull",True)
        for k in ("car","cover","frame"): J(f"document.querySelector('[data-sh=\"c:{k}\"]').click()"); pg.wait_for_timeout(700); sh("shop_"+k)
    def items():
        pg.evaluate("()=>__t.go('shop')"); pg.wait_for_timeout(1500)
        for k in ("veh_tank","cover_sunset","frame_dacha","title_legend","tomato10"): J(f"__t.shOpen('{k}')"); pg.wait_for_timeout(500); sh("it_"+k); rm()
        J("__t.shOpen('cover_sunset')"); pg.wait_for_timeout(300); J("document.querySelector('[data-o=buy]').click()"); pg.wait_for_timeout(900); ok("покупка",q("()=>window.BUY=='cover_sunset'")); sh("bought")
    def mapv():
        pg.evaluate("()=>__t.go('map')"); pg.wait_for_timeout(4000); pg.evaluate("()=>{const P=window.__M.leaderboard,n=new Date().toISOString();[[1,7.8915,98.2965],[2,7.8916,98.2967],[3,7.8210,98.2990],[4,7.7790,98.3060],[5,7.8800,98.3920]].forEach(([i,a,b])=>__t.W.pres.push({user_id:P[i].id,visible:true,lat:a,lng:b,updated_at:n,status:i==4?'Пью кофе у моря':''}))}"); pg.evaluate("()=>{document.querySelector('[data-smt=all]').click()}"); pg.wait_for_timeout(1500); sh("map"); J("document.querySelector('[data-sm=big]').click()"); pg.wait_for_timeout(500); sh("maplist"); J("document.querySelector('[data-sm=big]').click();document.querySelector('.sm-pin.evt').click()"); pg.wait_for_timeout(1300); sh("mapev"); J("document.querySelector('[data-sm=x]').click();document.querySelector('.sm-pin.who').click()"); pg.wait_for_timeout(1300); sh("mapwho"); J("document.querySelectorAll('#smTabs button')[3].click()"); pg.wait_for_timeout(1000); sh("maploc"); J("document.querySelectorAll('#smTabs button')[4].click()"); pg.wait_for_timeout(500); J("document.querySelector('.sm-row > button:nth-child(2)').click()"); pg.wait_for_timeout(1500); sh("route")
    def world():
        pg.evaluate("()=>__t.go('wld')"); pg.wait_for_timeout(1500); sh("world"); sh("worldfull",True); ok("блок монет",q("()=>!!document.querySelector('.sw-day')")); ok("режимы",q("()=>document.querySelectorAll('.sw-m').length")>=5)
        pg.evaluate("()=>document.querySelector('.sw-m').click()"); pg.wait_for_timeout(900); sh("mode"); ok("играть",q("()=>!!document.querySelector('.sq-veil [data-play]:not([disabled])')")); pg.evaluate("()=>document.querySelectorAll('.sq-veil').forEach(v=>v.remove())")
        pg.evaluate("()=>document.querySelector('.sw-new').click()"); pg.wait_for_timeout(900); sh("make1"); pg.evaluate("()=>document.querySelector('.sq-veil [data-kind=race]').click()"); pg.wait_for_timeout(1500); sh("make2"); pg.evaluate("()=>document.querySelectorAll('.sq-veil').forEach(v=>v.remove())")
    for n,f in [("home",home),("story",story),("cal",cal),("wallet",wallet),("react",react),("comp",comp),("find",find),("page",page),("map",mapv),("world",world),("rank",rank),("shop",shop),("items",items),("empty",empty)]: step(n,f)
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
