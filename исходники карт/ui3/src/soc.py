import sys,io,prof_base,hm,gvsrv
from hm import *
from PIL import Image
W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]; only=sys.argv[4].split(",") if len(sys.argv)>4 else None
hm.boot=gvsrv.boot
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,"" if c else x)
SEED=r"""()=>{const M=window.__M,P=M.leaderboard,id=i=>P[i%P.length].id,now=Date.now(),iso=h=>new Date(now-h*36e5).toISOString(),day=h=>new Date(now-h*36e5+36e5).toISOString().slice(0,10);
const im=(f,w,h)=>({u:'/'+f,t:'img',w,h});let n=0;const mk=(u,h,text,media,data,likes,com)=>({id:'p'+(++n),u:id(u),text,media:media||[],data:data||{},day:day(h),at:iso(h),likes,kinds:{heart:Math.ceil(likes*.6),lol:Math.floor(likes*.3),tomato:likes?1:0},mine:n==1?'heart':null,who:[id(2),id(3),id(4)],com,last:com?{u:id(3),t:'Ждём повтор на следующей неделе'}:null,votes:[3,5,1],vote:n==3?1:null});
window.FEED=[mk(1,.6,'Закат на Промтепе сегодня — просто космос. Кто завтра?',[im('ui3/sea.webp',900,700)],{place:{id:'prom',n:'Мыс Промтеп',la:7.7576,ln:98.3047}},14,3),mk(5,2,'Кто идёт на волейбол?',[],{},4,0),mk(2,5,'Где встречаем закат 31-го?',[],{poll:['Промтеп','Най Харн','Патонг']},9,2),mk(4,26,'Вчерашняя игра была лучшей за месяц, мафия держалась до последней ночи',[im('ui3/mafia.webp',800,800),im('ui3/party.webp',800,800)],{},21,6)];
const cp=o=>JSON.parse(JSON.stringify(o));M.so_feed=a=>((a&&a.p_user)||(window.FEEDN=(window.FEEDN||0)+1),0)||cp(FEED.filter(p=>(!a||!a.p_before||p.at<a.p_before)&&(!a||!a.p_day||p.day==a.p_day)&&(!a||!a.p_user||p.u==a.p_user)&&(!a||!a.p_place||p.data.place?.id==a.p_place)));
M.so_days=()=>{const o={};FEED.forEach(p=>o[p.day]=(o[p.day]||0)+1);return o};M.so_pulse=()=>[{k:'maf',day:day(20),at:iso(20),n:5,city:3,mafia:2,solo:0,u:[id(1),id(2),id(3),id(4),id(5)]},{k:'new',day:day(3),at:iso(3),n:2,u:[id(6),id(7)]},{k:'ach',day:day(22),at:iso(22),u:[id(3)],t:'Самый сонный',i:'',s:''}];
M.so_like=a=>{const p=FEED.find(x=>x.id==a.p_id);p.mine=a.p_kind;return cp(p)};M.so_vote=a=>{const p=FEED.find(x=>x.id==a.p_id);p.vote=a.p_opt;p.votes[a.p_opt]++;return cp(p)};
window.TK=[{id:'c1',u:id(3),t:'Я с вами!',at:iso(1)},{id:'c2',u:id(4),t:'Во сколько выезжаем?',at:iso(.5)}];M.so_talk=()=>cp(TK);M.so_say=a=>{TK.push({id:'c'+TK.length,u:me0,t:a.p_text||a.p_body||Object.values(a)[1],at:iso(0)});return cp(TK)};
M.so_post=a=>{window.POSTED=a.p;const p=mk(0,0,a.p.text,a.p.media,{...(a.p.place?{place:a.p.place}:{}),...(a.p.poll?{poll:a.p.poll}:{})},0,0);p.mine=null;FEED.unshift(p);return cp(p)};
M.so_modes_=()=>({modes:[{id:'m1',u:id(2),title:'Кофейный рывок',kind:'race',cfg:{p:['promthep','view','naiharn']},runs:14,at:iso(40)}],runs:{}});M.so_run=()=>({old:null,top:[]});M.so_routes_=()=>[];M.so_mode_save=()=>'m2';M.so_route_save=()=>'r1';
window.me0=P[0].id;
{const off=P.slice(0,24).map((p,i)=>({u:p.id,p:900-i*35,n:12-(i>>1),w:Math.max(0,20-i),h:i%5==0?3:0})),on=P.slice(0,12).reverse().map((p,i)=>({u:p.id,p:520-i*40,c:400-i*30,n:i%3?0:4}));const t=off.splice(0,1)[0];t.p=off[15].p+3;off.splice(15,0,t);window.GOT={};
M.so_rank=a=>{const c=new Date(Date.now()+36e5).toISOString().slice(0,8)+'01',L=P.slice(0,40).map((p,i)=>({u:p.id,p:2100-i*47,l:22-(i>>1)}));if(L.length>6){const x=L.shift();L.splice(5,0,x);L.forEach((y,i)=>y.p=2100-i*47)}const k=L.findIndex(x=>x.u==P[0].id)+1,o={m:c,now:true,left:177841,list:L,me:{k,sum:1865},prize:[500,300,200,100,100,50,50,50,50,50],steps:[[100,20],[300,50],[700,100],[1500,200],[3000,400]].map(([n,c])=>({n,c,got:!!GOT[n]}))};return cp(a&&a.p_m&&a.p_m<c?{...o,m:a.p_m,now:false,left:0,steps:[]}:o)};M.so_dacha_set=a=>{(window.DSET??=[]).push(a.p_k);return null};M.so_claim=a=>{(window.CLAIM??=[]).push(a.p_n);GOT[a.p_n]=1;return M.so_rank()};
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
    def top(): pg.evaluate("()=>{scrollTo(0,0);if(__t.S().view!='hub')__t.go('hub')}"); pg.wait_for_timeout(500)
    def home():
        ok("вкладки",q("()=>{const t=[...document.querySelectorAll('nav')].filter(x=>x.offsetHeight&&/Главная/.test(x.innerText)).map(x=>x.innerText).join();return /Планета/.test(t)&&/Игры/.test(t)&&!/WORLD|World|Мир/.test(t)}"),q("()=>[...document.querySelectorAll('nav')].filter(x=>x.offsetHeight&&/Главная/.test(x.innerText)).map(x=>x.innerText).join()")); sh("home"); sh("homefull",True)
        ok("старого нет",q("()=>!document.querySelector('#sqRings,#sqFeed,#sqNext,[data-sqst],[data-sqnew],[data-sqcal],#vHub .sq-post')")); ok("лента не грузится",q("()=>!window.FEEDN"),q("()=>window.FEEDN"))
        ok("две недели",q("()=>document.querySelectorAll('#ehCal [data-ehd]').length")==14); ok("сегодня одно",q("()=>document.querySelectorAll('#ehCal .d.now').length")==1); ok("карточек не больше 4",0<q("()=>document.querySelectorAll('#ehDay .ec').length")<=4)
        ok("ник целиком",q("()=>{const h=document.querySelector('#sqBarH h1');return h.textContent.replace(/\\s+/g,' ')==window.__M.leaderboard[0].nick&&h.scrollWidth<=h.clientWidth+1&&getComputedStyle(h).textOverflow!='ellipsis'}")); ok("живой логотип",q("()=>!!document.querySelector('#sqBarH .eh-d').firstElementChild"))
        ok("кнопки не мельче 44",not SMALL(),SMALL())
    def SMALL(): return q("()=>[...document.querySelectorAll('.eh button,.eh a')].filter(x=>x.offsetWidth&&!x.closest('[inert]')&&!x.matches('.gr')&&(x.offsetHeight<44||x.offsetWidth<40)).map(x=>(x.className||x.innerText)+' '+x.offsetWidth+'x'+x.offsetHeight)")
    def who():
        ok("кто был",q("()=>/Кто был/.test(document.querySelector('#sqWho').innerText)")); J("document.querySelector('[data-sqwhoon]').click()"); pg.wait_for_timeout(400); sh("who"); J("document.querySelector('#sqWho [data-sqcm]').click()"); pg.wait_for_timeout(200); J("document.querySelector('#sqWho [data-sqcame]').click()"); pg.wait_for_timeout(700)
        ok("отметка ушла",q("()=>window.CAME&&CAME.p_u.length==3"),q("()=>JSON.stringify(window.CAME)")); ok("плашка закрылась",q("()=>!document.querySelector('#sqWho').innerText.trim()"))
    def cal():
        top(); J("document.querySelector('#ehCal .mo').click()"); pg.wait_for_timeout(500); ok("месяц раскрылся",q("()=>document.querySelectorAll('#ehCal [data-ehd]').length")>=28); sh("month"); J("[...document.querySelectorAll('#ehCal [data-ehm]')].pop().click()"); pg.wait_for_timeout(500); sh("month2"); J("document.querySelector('#ehCal .gr').click()"); pg.wait_for_timeout(500); ok("свернулся",q("()=>document.querySelectorAll('#ehCal [data-ehd]').length")==14)
        d=q("()=>{const b=[...document.querySelectorAll('#ehCal .d')].filter(x=>/ивент/.test(x.getAttribute('aria-label')));const x=b[b.length-1];x.click();return x.dataset.ehd}"); pg.wait_for_timeout(600); sh("day"); ok("день выбран",q("()=>document.querySelector('#ehCal [aria-pressed=true]').dataset.ehd")==d and q("()=>[...document.querySelectorAll('#ehDay .ec')].map(x=>x.dataset.day).join()").startswith(d))
        d=q("()=>{const x=[...document.querySelectorAll('#ehCal .d')].find(x=>!/ивент/.test(x.getAttribute('aria-label'))&&!x.classList.contains('past'));x.click();return x.dataset.ehd}"); pg.wait_for_timeout(500); sh("day0"); J("document.querySelector('#ehDay [data-ehnew]').click()"); ok("собрать людей",q("()=>!!document.querySelector('.evk,.evk-g,[class*=evk]')")); rm(); pg.wait_for_timeout(650); J("document.querySelector('#ehCal .nw').click()"); pg.wait_for_timeout(300); ok("кнопка ивента",q("()=>!!document.querySelector('[class*=evk]')")); rm()
        J("document.querySelector('#ehCal .d.now').click()"); pg.wait_for_timeout(300)
    def card():
        top(); r=q("()=>{const c=[...document.querySelectorAll('#ehDay .ec')].find(x=>x.querySelector('[data-wjoin]'));if(!c)return 0;window.CK=c.dataset.kind+c.dataset.id;c.querySelector('[data-wjoin]').click();return 1}"); ok("есть куда записаться",r); pg.wait_for_timeout(1200); sh("join")
        ok("запись с карточки",q("()=>/Записал тебя|Ты идёшь/.test(document.body.innerText)")); rm()
        J("document.querySelector('#ehDay .ec-p').click()"); pg.wait_for_timeout(500); ok("карточка открывает ивент",q("()=>!!window.EVOPEN||!!document.querySelector('.veil')")); J("window.EVOPEN=null")
    def strip():
        top(); pg.mouse.move(W/2,H/2); pg.mouse.wheel(0,500); pg.wait_for_timeout(700); ok("полоска при прокрутке",q("()=>document.querySelector('#ehMini').classList.contains('on')")); sh("strip"); J("scrollTo(0,0)"); pg.wait_for_timeout(500); ok("полоска ушла",q("()=>!document.querySelector('#ehMini').classList.contains('on')"))
    def logo(): top(); pg.click("#sqBarH .eh-d"); pg.wait_for_timeout(1200); ok("логотип — выбор дачи",q("()=>document.querySelectorAll('.dc-l button').length")==5); sh("dacha"); J("[...document.querySelectorAll('.dc-l button')].find(x=>/Дананг/.test(x.innerText)).click()"); pg.wait_for_timeout(1300); sh("danang"); ok("ивенты Пхукета ушли",q("()=>!/Мафия/.test(document.querySelector('#ehDay').innerText)")); J("__t.dchSet('phuket')"); pg.wait_for_timeout(700); rm()
    def wall():
        top(); J("document.querySelector('#ehLow .eh-all').click()"); pg.wait_for_timeout(1300); ok("стена открылась",q("()=>__t.S().view")=="plans"); sh("wall"); sh("wallfull",True); n=q("()=>document.querySelectorAll('#vPlans .ew-t').length"); ok("афиши есть",n>3,n); ok("первая плитка — свой ивент",q("()=>document.querySelector('#vPlans .ew-g').firstElementChild.matches('.ew-new')"))
        J("window.EVMAKE=null;document.querySelector('.ew-new').click()"); pg.wait_for_timeout(300); ok("свой ивент",q("()=>!!document.querySelector('[class*=evk]')")); rm(); pg.wait_for_timeout(650); J("window.EVOPEN=null;document.querySelector('.ew-t').click()"); pg.wait_for_timeout(400); ok("афиша открывается",q("()=>!!document.querySelector('.veil')")); sh("evopen"); rm()
        c={}
        for f in ("live","net","my"): J(f"document.querySelector('[data-ewf={f}]').click()"); pg.wait_for_timeout(300); sh("wall_"+f); c[f]=q("()=>document.querySelectorAll('#vPlans .ew-t').length")
        ok("фильтры делят",c["live"]+c["net"]==n and 0<c["my"]<n,(n,c)); J("document.querySelector('[data-ewf=all]').click()"); pg.evaluate("()=>{__t.go('hub');__t.go('plans')}"); pg.wait_for_timeout(900); pg.evaluate("()=>__t.u3Refresh()"); pg.wait_for_timeout(100); ok("старый список не лезет",q("()=>!!document.querySelector('#vPlans .ew-h')")); top()
    def wallet(): top(); J("document.querySelector('#sqBarH .sq-w').click()"); pg.wait_for_timeout(1500); sh("wallet"); J("document.querySelector('[data-wl=goal]').click()"); pg.wait_for_timeout(500); sh("goal"); rm(); pg.evaluate("()=>__t.go('hub')"); pg.wait_for_timeout(400)
    def find():
        top(); J("document.querySelector('#sqBarH [data-sqb=find]').click()"); pg.wait_for_timeout(900); sh("find"); ok("все дачники",q("()=>{const v=document.querySelector('.pl-sh');return v.querySelectorAll('.pt').length==__t.people_().length&&/^\\d+ дачник/.test(v.querySelector('h2').innerText)}"),q("()=>document.querySelector('.pl-sh').querySelectorAll('.pt').length+' '+document.querySelector('.pl-sh h2').innerText")); pg.fill(".sq-in input","волейб"); pg.wait_for_timeout(500); sh("find2"); J("window.EVOPEN=null;[...document.querySelectorAll('.pl-e button')].find(x=>/Волейбол/.test(x.innerText)).click()"); pg.wait_for_timeout(600); ok("поиск открывает ивент",q("()=>!!document.querySelector('.veil,[class*=evo]')")); rm()
        J("__t.go('crew')"); pg.wait_for_timeout(500); ok("прежний экран ведёт в список",q("()=>!!document.querySelector('.pl-sh')&&__t.S().view=='hub'")); pg.fill(".sq-in input","р"); pg.wait_for_timeout(300); J("document.querySelector('.pl-sh .pt').click()"); pg.wait_for_timeout(900); ok("открылась страничка",q("()=>__t.S().view")=="profile"); J("__t.goBack()"); pg.wait_for_timeout(700); ok("назад в список",q("()=>document.querySelector('.pl-sh input')?.value")=="р"); rm()
    def page():
        pg.evaluate("()=>__t.go('profile',window.__M.leaderboard[1].id)"); pg.wait_for_timeout(1600); sh("page"); sh("pagefull",True); ok("чужая страничка",q("()=>!!document.querySelector('[data-pp=tomato]')&&!document.querySelector('.prof-card').offsetHeight"))
        pg.evaluate("()=>__t.go('profile',me0)"); pg.wait_for_timeout(1600); sh("mypage"); sh("mypagefull",True); ok("карт нет",q("()=>!/Карты/.test(document.querySelector('#sqPage').innerText)")); ok("медали",q("()=>document.querySelectorAll('.pp-m .md').length")==5); J("document.querySelectorAll('.pp-m button')[2].click()"); pg.wait_for_timeout(1300); sh("medal"); J("document.querySelector('[data-flip]').click()"); pg.wait_for_timeout(1100); sh("medal2"); rm()
        J("document.querySelector('.pp-g').click()"); pg.wait_for_timeout(500); sh("set"); J("document.querySelector('[data-us=nick]').click()"); pg.wait_for_timeout(600); sh("nick"); J("__t.go('profile',me0)"); pg.wait_for_timeout(1200); J("document.querySelector('.pp-g').click();document.querySelector('[data-us=style]').click()"); pg.wait_for_timeout(800); sh("style"); J("document.querySelector('[data-tpcancel]').click()"); pg.wait_for_timeout(900)
    def empty(): top(); J("const E=__t.ev;E.list=[];__t.sp.events=[];for(const k in __t.EVW)if(Array.isArray(__t.EVW[k]))__t.EVW[k].length=0;__t.ce.list.length=0;__t.sp.list&&(__t.sp.list.length=0);__t.ev.list&&(__t.ev.list.length=0);__t.sqHome()"); pg.wait_for_timeout(500); sh("empty",True); ok("пустой день",q("()=>/Собрать людей/.test(document.querySelector('#ehDay').innerText)"),q("()=>document.querySelector('#ehDay').innerText.slice(0,80)"))
    def rank():
        pg.evaluate("()=>__t.go('rank')"); pg.wait_for_timeout(1300); sh("rank"); sh("rankfull",True); J("document.querySelector('[data-rk=get]').click()"); pg.wait_for_timeout(500); sh("rain"); pg.wait_for_timeout(1000); ok("копилка",q("()=>window.CLAIM&&CLAIM.join()=='100,300,700,1500'"),q("()=>String(window.CLAIM)"))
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
    for n,f in [("home",home),("who",who),("cal",cal),("card",card),("strip",strip),("logo",logo),("wallet",wallet),("find",find),("wall",wall),("page",page),("map",mapv),("world",world),("rank",rank),("shop",shop),("items",items),("empty",empty)]: step(n,f)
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
