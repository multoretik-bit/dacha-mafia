# я на карте своей дачи: python -X utf8 onme.py W H имя
import sys,re,io,json,hm,gvsrv
from hm import *
from PIL import Image
W=int(sys.argv[1]); H=int(sys.argv[2]); T=sys.argv[3]
SEED=re.search(r'SEED=r"""(.*?)"""',io.open("soc.py",encoding="utf-8").read(),re.S).group(1)
MOCK=re.search(r'MOCK=r"""(.*?)"""',io.open("wq/onlt.py",encoding="utf-8").read(),re.S).group(1)
def boot(p,w,h):
    b,pg,errs=gvsrv.boot(p,w,h); CJ=io.open("cities.json",encoding="utf-8").read()
    pg.route("**/soc/cities.json*",lambda r:r.fulfill(status=200,body=CJ,headers={"content-type":"application/json"})); pg.route("**/faces/*.jpg*",lambda r:r.fulfill(status=200,body=io.open("faces/"+r.request.url.split("/")[-1].split("?")[0],"rb").read(),headers={"content-type":"image/jpeg"})); return b,pg,errs
hm.boot=boot
ok=lambda n,c,x="":print("OK " if c else "FAIL",n,"" if c else x)
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); q=lambda j,*a:pg.evaluate(j,*a); w=pg.wait_for_timeout; q(MOCK); q(SEED); w(1200); q("(m)=>{window.MORE=m}",len(sys.argv)>4)
    def ready():
        for i in range(24):
            if q("()=>document.querySelector('#vMap').classList.contains('go')&&__t.GB.map.areTilesLoaded()"): break
            w(500)
    sh=lambda n:pg.screenshot(path=f"onme_{T}_{n}.png",timeout=40000)
    # как у владельца: PREMIUM со значком-картой, фото, раньше показывал себя в Пхукете; трое других онлайн, двое в Дананге
    q("""()=>{const L=window.__M.leaderboard,fix=(P)=>P.forEach(x=>{if(x.id==='u1')x.tg_photo='/faces/3.jpg';if(x.id==='u7')x.tg_photo='/faces/5.jpg';if(x.id==='u8')x.tg_photo='/faces/7.jpg';if(x.id==='u2')x.tg_photo='/faces/9.jpg'});fix(__t.people_());if(Array.isArray(L))fix(L);
      __t.premiumIds_().add('u1');__t.premIcons.set('u1','f:man');LST.length=0;LST.push(['u2','Бали','ID',-8.5,115.2],['u5','Москва','RU',55.8,37.6],['u6','Москва','RU',55.8,37.6]);if(window.MORE)LST.push(['u7','Дананг','VN',16,108.2],['u8','Дананг','VN',16,108.2]);
      const w=window.__M.so_world;__t.EVW.dof={u2:'bali',u5:'moscow',u6:'moscow',u7:'danang',u8:'danang'};HS={on:false,mode:'city',n:'Пхукет',cc:'TH',la:7.9,ln:98.3};__t.ONL.at=0;return __t.onlBeat()}"""); w(500)
    q("()=>__t.dchSet('danang')"); w(700); q("()=>__t.go('map')"); w(1500); ready(); w(1500); sh("off")
    q("()=>document.querySelector('#onlBar .os').click()"); w(2500); ready(); w(1200); sh("on")
    L=lambda:q("()=>[...__t.GB.N.entries()].map(([k,n])=>k+(n.off?' (за краем)':'')).join(' | ')"); print(L()); print(q("()=>JSON.stringify(CALLS.filter(x=>x.p_do=='on').at(-1))"))
    z=q("()=>{const e=[...document.querySelectorAll('.gb-p.self:not(.lab)')].find(x=>!x.classList.contains('off'));if(!e)return null;const r=e.firstElementChild.getBoundingClientRect();return[r.x,r.y,r.width,r.height]}"); ok("я на карте Дананга",bool(z),str(z))
    if z:
        d=Image.open(f"onme_{T}_on.png"); k=d.width/W; x,y,a,h=z; d.crop((int(max(0,x-60)*k),int(max(0,y-50)*k),int((x+a+60)*k),int((y+h+70)*k))).resize((int((a+120)*3),int((h+120)*3))).save(f"onme_{T}_z.png")
    # издалека: лица на билетике; сменил дачу — метка переехала
    q("()=>{const k=__t.GB;document.querySelector('[data-gb=far]')?.click()}"); w(2600); ready(); w(900); sh("far"); print("планета:",q("()=>[...document.querySelectorAll('.gb-p.club:not(.lab)')].map(x=>x.getAttribute('aria-label')+' лиц '+x.querySelectorAll('em>*').length).join(' | ')"))
    q("()=>__t.dchSet('bali')"); w(2600); ready(); w(900); sh("bali"); ok("переехал на Бали",q("()=>{const c=CALLS.filter(x=>x.p_do=='on').at(-1);return c.p_n==='Бали'&&!!document.querySelector('.gb-p.self:not(.lab):not(.off)')||(c.p_n==='Бали'&&[...__t.GB.N.keys()].includes('o|bali'))}"),q("()=>JSON.stringify(CALLS.at(-1))+[...__t.GB.N.keys()].join()"))
    q("()=>document.querySelector('#onlBar .os').click()"); w(900); ok("выключил — меня нет на карте",q("()=>!document.querySelector('.gb-p.self:not(.off)')"))
    print("ошибки",errs[:5]); b.close()
