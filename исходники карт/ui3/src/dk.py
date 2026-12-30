# тёмная тема: снимки экранов и контраст подписей. python -X utf8 dk.py W H имя шаги [light]
import sys,re,io,hm,gvsrv
from hm import *
W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]; only=sys.argv[4].split(",") if len(sys.argv)>4 and sys.argv[4]!="all" else None; LT="light" in sys.argv
SEED=re.search(r'SEED=r"""(.*?)"""',io.open("soc.py",encoding="utf-8").read(),re.S).group(1); OLD="old" in sys.argv
def boot(p,w,h):
    b,pg,errs=gvsrv.boot(p,w,h); CJ=io.open("cities.json",encoding="utf-8").read(); pg.route("**/soc/cities.json*",lambda r:r.fulfill(status=200,body=CJ,headers={"content-type":"application/json"})); return b,pg,errs
hm.boot=boot
AUD=r"""()=>{const P=s=>{const m=s.match(/rgba?\(([^)]+)\)/);if(!m)return null;const a=m[1].split(/[ ,\/]+/).map(Number);return [a[0],a[1],a[2],a.length>3?a[3]:1]},L=c=>{const f=x=>(x/=255)<=.03928?x/12.92:((x+.055)/1.055)**2.4;return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])},out=new Map();
const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const t=n.textContent.trim();if(!t||!/[A-Za-zА-Яа-я0-9]/.test(t))continue;const e=n.parentElement;if(!e||/SCRIPT|STYLE|OPTION/.test(e.tagName))continue;const cs=getComputedStyle(e);if(cs.visibility=='hidden'||+cs.opacity<.15)continue;const r=document.createRange();r.selectNodeContents(n);const b=r.getClientRects()[0];if(!b||b.width<3||b.top<0||b.bottom>innerHeight||b.left<0||b.right>innerWidth)continue;
const x=b.left+Math.min(b.width/2,30),y=b.top+b.height/2,S=document.elementsFromPoint(x,y),i=S.findIndex(q=>q===e||e.contains(q)||q.contains(e));if(i<0||!(S[0]===e||e.contains(S[0])||S[0].contains(e)))continue;let bg=[0,0,0],al=0,img=false;const add=c=>{const k=c[3]*(1-al);bg=bg.map((v,j)=>v+c[j]*k);al+=k};
for(const q of S.slice(i)){const c=getComputedStyle(q);if(/^(IMG|CANVAS|VIDEO|svg)$/i.test(q.tagName)&&q!==e){img=true;break}const bi=c.backgroundImage;if(bi!='none'){if(/url\("(?!data)/.test(bi)){img=true;break}const g=[...bi.replace(/url\([^)]*\)/g,'').matchAll(/rgba?\([^)]+\)/g)].map(m=>P(m[0]));const G=g.filter(q=>q[3]>.4);if(G.length){const a=[0,1,2].map(j=>G.reduce((s,v)=>s+v[j],0)/G.length);add([...a,1])}}const bc=P(c.backgroundColor);if(bc&&bc[3])add(bc);if(al>.97)break}
if(img)continue;if(al<.97){const d=document.documentElement.classList.contains('dark');add(d?[10,18,56,1]:[255,255,255,1])}const f=P(cs.webkitTextFillColor)||P(cs.color);if(!f)continue;const F=f.slice(0,3).map((v,j)=>v*f[3]+bg[j]*(1-f[3])),l1=L(F),l2=L(bg),k=(Math.max(l1,l2)+.05)/(Math.min(l1,l2)+.05),big=parseFloat(cs.fontSize)>=20;if(k<(big?2.6:3.4)){let p=e,s=[];for(let z=0;z<4&&p&&p!==document.body;z++,p=p.parentElement)s.unshift((p.id?'#'+p.id:p.tagName.toLowerCase())+(typeof p.className=='string'&&p.className?'.'+p.className.trim().split(/\s+/).slice(0,3).join('.'):''));const key=s.join(' > ');if(!out.has(key))out.set(key,k.toFixed(1)+' «'+t.slice(0,24)+'» rgb('+F.map(Math.round)+') на rgb('+bg.map(Math.round)+')')}}return [...out].map(([a,b])=>b+'  '+a)}"""
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); q=lambda j,*a:pg.evaluate(j,*a); w=pg.wait_for_timeout
    if not LT: q("()=>localStorage.setItem('dachaTheme','dark')")
    pg.evaluate(SEED if not OLD else SEED.replace("__t.setGrant(true)","__t.setGrant(false)")); 
    if not LT: q("()=>{localStorage.setItem('dachaTheme','dark');dachaThm.apply()}")
    w(1500); q("()=>{__t.RKS.at=0}"); fs=[]
    def sh(n):
        f=f"{SP}/dk_{T}_{n}.png"; q("()=>document.querySelectorAll('.toast').forEach(x=>x.remove())"); pg.screenshot(path=f,timeout=40000); fs.append(f); A=q(AUD); print("==",n,len(A)); [print("  ",x[:330]) for x in A[:14]]
        if not LT:
            Y=q("""()=>{const o=new Set();for(const e of document.body.querySelectorAll('*')){const r=e.getBoundingClientRect();if(r.width<innerWidth*.8||r.height<36||r.top>innerHeight||r.bottom<0||e.closest('.evp,#dw'))continue;for(const pe of[null,'::before','::after']){const c=getComputedStyle(e,pe);if(c.visibility=='hidden'||pe&&c.content=='none')continue;const cols=[c.backgroundColor,...(c.backgroundImage.replace(/url\\([^)]*\\)/g,'').match(/rgba?\\([^)]+\\)/g)||[])];for(const k of cols){const m=(k.match(/[\\d.]+/g)||[]).map(Number);if(k.startsWith('color('))m.splice(0,m.length,...m.map((v,i)=>i<3?v*255:v));if((m[3]??1)>.5&&m[0]>200&&m[1]>150){o.add((e.id?'#'+e.id:e.tagName)+'.'+(e.className?.baseVal??e.className)+(pe||'')+' '+k+' '+Math.round(r.height));break}}}}return [...o]}""")
            Y and print("   ярко:",*[y[:120] for y in Y[:6]],sep="\n      ")
        q("()=>document.documentElement.scrollWidth>innerWidth") and print("FAIL ширина",n)
    rm=lambda:q("()=>document.querySelectorAll('.veil,.sq-view').forEach(x=>{x.off?.();x.remove()})")
    go=lambda v,a=None,ms=1300:(q("([v,a])=>__t.go(v,a??undefined)",[v,a]),w(ms))
    J=lambda s:q("()=>{"+s+"}")
    def low(n): q("()=>scrollBy(0,innerHeight*.78)"); w(350); sh(n)
    S={}
    def step(f): S[f.__name__]=f; return f
    @step
    def home(): go("hub"); sh("home"); low("home2"); low("home3"); J("scrollTo(0,0);document.querySelector('#ehCal .mo')?.click()"); w(500); sh("month"); J("document.querySelector('#ehCal .gr')?.click()")
    @step
    def planet(): go("map",ms=6500); sh("planet"); J("__t.dchSet('phuket')"); w(4000); sh("phuket")
    @step
    def games(): go("wld"); sh("games"); low("games2"); low("games3")
    @step
    def rank():
        go("rank"); sh("rank"); low("rank2"); low("rank3")
        for k in("mafia","foot"): J(f"scrollTo(0,0);document.querySelector('[data-rk=\"g:{k}\"]').click()"); w(2300); sh("rk_"+k); low("rk2_"+k)
    @step
    def shop(): go("shop"); sh("shop"); low("shop2"); low("shop3"); J("__t.shOpen('cover_sunset')"); w(500); sh("shopit"); rm()
    @step
    def plans(): go("plans"); sh("plans"); low("plans2")
    @step
    def prof(): go("profile","u1",1700); sh("me"); low("me2"); low("me3"); J("scrollTo(0,0);document.querySelector('[data-pfe=open],.pp-g:not(.bk),[data-a=set]')?.click()"); w(700); sh("set"); J("document.querySelector('[data-pfe=x],[data-us=close]')?.click()"); w(400); go("profile","u2",1500); sh("other"); low("other2"); low("other3")
    @step
    def find(): go("hub"); J("document.querySelector('[data-sqb=find]').click()"); w(700); sh("find"); rm(); J("__t.dchSheet()"); w(400); sh("dacha"); rm(); J("document.querySelector('#sqBarH .sq-w').click()"); w(1000); sh("wallet"); rm(); J("__t.onlSheet()"); w(400); sh("onl"); rm()
    @step
    def ev(): 
        go("hub"); J("document.querySelector('#ehDay .ec-p').click()"); w(900); sh("ev1"); rm(); J("__t.evOpen({kind:'volley',id:__t.sp.events[0]?.id,day:__t.sp.events[0]?.day})"); w(900); sh("ev2"); rm(); J("document.querySelector('#ehCal .nw').click()"); w(800); sh("mk"); J("document.querySelectorAll('.evk-g button,[data-kt]')[1]?.click()"); w(900); sh("mk2"); q("()=>document.querySelectorAll('[class*=evk]').forEach(x=>x.closest('.veil,.sq-view')?.remove())"); rm()
    @step
    def misc():
        for v in("inbox","auth","host","events","premium","fm","tree"): 
            try: go(v); sh("v_"+v)
            except Exception as e: print("FAIL",v,str(e)[:150])
    @step
    def oldv():
        for v in("hub","plans","crew","ratings"): go(v); sh("o_"+v); low("o2_"+v)
        go("profile","u1",1700); sh("o_me"); low("o2_me"); J("document.querySelector('[data-a=set]')?.click()"); w(400); sh("o_set"); J("document.querySelector('[data-us=close]')?.click()"); go("profile","u2",1500); sh("o_other")
    @step
    def oldm():
        for v,x in(("sport","volley"),("sport","foot"),("sport","bunker"),("sportlist","volley"),("cevent","c1"),("month",None),("deck",None),("people",None),("home",None),("events",None),("player",None),("pay",None),("chat",None),("card",None),("notes",None)):
            try: go(v,x,1000); rm(); sh("m_"+v+(x or "")[:3])
            except Exception as e: print("FAIL",v,str(e)[:150])
    @step
    def oldg():
        for k in("chess","checkers","nardy","sea","durak","poker","monopoly"):
            try: go("game","local:"+k+":bot",1100); rm(); sh("g_"+k)
            except Exception as e: print("FAIL",k,str(e)[:150])
    @step
    def oldh():
        J("__t.setMe({...window.__M.leaderboard[0],canHost:true,is_host:true})")
        for v in("host","count","pick","roles","deal","live","done","req","auth","shron"):
            try: go(v,None,1000); rm(); sh("h_"+v)
            except Exception as e: print("FAIL",v,str(e)[:150])
    for n,f in S.items():
        if (only and n not in only) or (not only and n[:3]=="old"): continue
        try: f()
        except Exception as e: print("FAIL",n,str(e)[:260].replace("\n"," "))
        try: rm()
        except Exception: pass
    print("ошибки",errs[:5]); b.close()
from PIL import Image
if fs:
    c=8; ims=[Image.open(f).convert("RGB") for f in fs]; w0=300; hh=int(w0*H/W); s=Image.new("RGB",(c*(w0+6),-(-len(ims)//c)*(hh+6)),"#777")
    for i,m in enumerate(ims): s.paste(m.resize((w0,hh)),((i%c)*(w0+6),(i//c)*(hh+6)))
    s.save(f"{SP}/dk_{T}.jpg",quality=90)
