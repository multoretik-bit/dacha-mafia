def home():
    q("()=>__t.go('hub')"); w(900); sh("home"); ok("точки на карточках",q("()=>document.querySelectorAll('#ehDay .ew-m').length")>0)
    pg.locator("[data-hsgo]").scroll_into_view_if_needed(); q("()=>scrollBy(0,140)"); w(300); sh("low"); c("[data-hsgo]"); w(500); sh("open")
    ok("игр две-три",q("()=>document.querySelectorAll('.hs-g section').length")>=3,q("()=>document.querySelectorAll('.hs-g section').length"))
    c(".hs-g section[data-k=mafia] [data-hs=lead] >> nth=1"); w(900); ok("мафия открывает стол",q("()=>document.documentElement.dataset.v")=="host",q("()=>document.documentElement.dataset.v")); sh("host")
def wall():
    q("()=>__t.go('plans')"); w(900); sh("wall"); n=q("()=>[document.querySelectorAll('#vPlans .ew-t').length,document.querySelectorAll('#vPlans .ew-m').length]"); ok("точки на всех афишах",n[0]==n[1],n)
    # точки не наезжают на время
    ok("точки не на времени",q("""()=>[...document.querySelectorAll('#vPlans .ew-c')].every(c=>{const a=c.querySelector('.ew-m i').getBoundingClientRect(),b=c.querySelector('.evp-w').getBoundingClientRect();return a.left>b.right-1||a.top>b.bottom})"""),q("""()=>[...document.querySelectorAll('#vPlans .ew-c')].map(c=>{const a=c.querySelector('.ew-m i').getBoundingClientRect(),b=c.querySelector('.evp-w').getBoundingClientRect();return [Math.round(a.left-b.right),c.querySelector('.evp-w').textContent]}).filter(x=>x[0]<0)"""))
    k=q("()=>{const L=__t.ce.list.filter(e=>e.weekly);return L.length}"); print("еженедельных",k)
    c("#vPlans .ew-m >> nth=0"); w(450); sh("more1"); q("()=>document.querySelectorAll('.veil').forEach(x=>x.remove())"); w(700)
    kk=q("()=>[...document.querySelectorAll('#vPlans .ew-m')].map(b=>b.dataset.hsm)"); m=[x for x in kk if x.startswith("mafia")][0]; v=[x for x in kk if x.startswith("volley")]
    pg.locator(f"#vPlans [data-hsm='{m}']").first.click(); w(450); sh("more_maf"); c("[data-hs=del]"); w(450); sh("del_maf"); c("[data-hst]"); w(150); ok("переключатель",q("()=>document.querySelector('[data-hst]').getAttribute('aria-checked')")=="false"); c("[data-hst]"); w(100)
    n=q("()=>document.querySelectorAll('#vPlans .ew-t').length"); pg.locator("[data-hsy]").dblclick(); w(900); C=q("()=>window.CNC"); ok("отмена один раз",len(C)==1 and C[0]["p_kind"]=="mafia",C); ok("бот предупредит",q("()=>INV.some(x=>x.action=='event_off'&&x.id=='off1')")); sh("after")
    if v:
        w(500); pg.locator(f"#vPlans [data-hsm='{v[0]}']").first.click(); w(450); sh("more_vol")
def weekly():
    q("()=>{const e=__t.ce.list.find(x=>x.weekly)||__t.ce.list.find(x=>x.status=='approved');e.weekly=true;window.WK=e.id;const d=__t.ceDates(e,__t.bkkToday(),'2027-02-20');window.WD=d;e.csignups=[...(e.csignups||[]),{day:d[1],user_id:window.__M.leaderboard[3].id,created_at:'2026-12-30T00:00:00Z',profiles:window.__M.leaderboard[3]}]}")
    q("()=>__t.go('plans')"); w(800); d=q("()=>WD"); print("даты",d[:4])
    q("()=>__t.hsMore('community|'+WK+'|'+WD[1])"); w(450); sh("wk_more"); c("[data-hs=del]"); w(450); sh("wk_del"); ok("две кнопки выбора",q("()=>document.querySelectorAll('[data-hsa]').length")==2)
    c("[data-hsa='1']"); w(200); sh("wk_all"); c("[data-hsa='0']"); w(150); c("[data-hsy]"); w(900); C=q("()=>window.CNC.slice(-1)[0]"); ok("одна дата",C["p_all"]==False and C["p_day"]==d[1],C); 
def errs2():
    q("()=>{window.CNCERR='check: удалить может только организатор'}"); q("()=>__t.go('plans')"); w(700); c("#vPlans .ew-m >> nth=0"); w(400); c("[data-hs=del]"); w(400); c("[data-hsy]"); w(500); ok("ошибка словами",q("()=>/рганизатор/.test(document.querySelector('.toast')?.textContent||'')"),q("()=>document.querySelector('.toast')?.textContent")); ok("окно осталось",q("()=>!!document.querySelector('[data-hsy]')")); sh("err")
def org():
    for k in ("volley","foot"):
        q("(k)=>__t.go('sportorg',k)",k); w(1500); sh("org_"+k,True); ok("новый вид "+k,q("()=>document.querySelector('#vSport').classList.contains('mo')&&!!document.querySelector('.hs-h')"))
    if q("()=>!!document.querySelector('[data-so][data-k=w][data-d=\"1\"]')"):
        c("[data-so][data-k=w][data-d='1'] >> nth=0"); c("[data-so][data-k=w][data-d='1'] >> nth=0"); c("[data-so][data-k=l][data-d='1'] >> nth=1"); w(200); ok("счёт",q("()=>document.querySelector('.hs-s .w b').textContent")=="2"); sh("org_cnt")
        c("[data-moback]"); w(400); sh("org_back"); ok("спросил про выход",q("()=>/без сохранения/.test(document.body.textContent)"))
        q("()=>document.querySelectorAll('.veil').forEach(x=>x.remove())")
    q("()=>{__t.sp.series=[{id:'z1',sport:'volley',dow:6,start_time:'08:30:00',price:0,active:true,place_id:null,note:''},{id:'z2',sport:'volley',dow:2,start_time:'16:30:00',price:250,active:true,place_id:'p1',note:''},{id:'z3',sport:'volley',dow:4,start_time:'19:00:00',price:0,active:false,place_id:null,note:''}]}"); q("()=>__t.go('sportorg','volley')"); w(1300)
    if q("()=>document.querySelectorAll('[data-seredit]').length"): c("[data-seredit] >> nth=0"); w(300)
    sh("org_ser",True)
def page():
    k=q("()=>{const m=__t.ev.list.find(e=>e.status=='open');return 'mafia|'+m.id+'|'+m.day}"); a=k.split("|"); q("(a)=>__t.evOpen({kind:a[0],id:a[1],day:a[2]})",a); w(900); sh("ev_maf"); q("()=>{const e=document.querySelector('.evo-pg[data-kind=mafia]');e.scrollTop=9999;e.querySelector('.evo-r').scrollTop=9999}"); w(300); sh("ev_maf2")
    ok("у игры есть удалить",q("()=>!!document.querySelector('.evo-pg[data-kind=mafia] [data-evm=del]')")); ok("вести игру",q("()=>!!document.querySelector('.evo-pg[data-kind=mafia] [data-evm=lead]')"))
def lst():
    q("()=>__t.go('sportlist','volley')"); w(1500); sh("list",True); q("()=>__t.go('events')"); w(1200); sh("events",True); q("()=>__t.go('home')"); w(1200); sh("homemaf",True)
for n,f in [("home",home),("wall",wall),("weekly",weekly),("errs",errs2),("org",org),("page",page),("lst",lst)]: step(n,f)
