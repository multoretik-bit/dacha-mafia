import sys; from rsb import *
from PIL import Image
th=sys.argv[1]
with sync_playwright() as p:
    me=me_of("member"); b,pg,errs=start(p,"member",theme=th,lag=60); pg.wait_for_function("()=>document.querySelector('#ehCal')",timeout=20000); pg.wait_for_timeout(1500); pg.evaluate("()=>{window.__off=1}"); ims=[]
    def sh(): f=f"{SP}/dnf_{th}.png"; pg.screenshot(path=f); ims.append(Image.open(f).convert("RGB").resize((330,714),3))
    sh(); pg.evaluate("()=>__t.dchSheet()"); pg.wait_for_timeout(500); sh()
    pg.evaluate("()=>document.querySelector('[data-dc=danang]').click()")
    pg.wait_for_function("()=>document.querySelector('.dn-fly.go')"); pg.evaluate("()=>{for(const a of document.getAnimations())if(a.animationName?.startsWith('dn'))a.pause()}")
    for t in (180,520,900,1300,1780):
        pg.evaluate("(t)=>{for(const a of document.getAnimations())if(a.animationName?.startsWith('dn'))a.currentTime=t}",t); pg.wait_for_timeout(120); sh()
    pg.evaluate("()=>document.querySelector('.dn-fly')?.remove()"); pg.wait_for_timeout(600)
    print(pg.evaluate("()=>[document.documentElement.className.includes('dn'),document.documentElement.dataset.dc,localStorage.dachaTint,document.querySelector('meta[name=theme-color]').content]"))
    sh(); pg.evaluate("()=>{const d=[...document.querySelectorAll('#ehCal .d')].filter(x=>!x.querySelector('i')&&!x.classList.contains('past'));d[1].click()}"); pg.wait_for_timeout(700); sh()
    pg.evaluate("()=>scrollTo(0,document.querySelector('.dn-drg').getBoundingClientRect().top+scrollY-330)"); pg.wait_for_timeout(900); sh()
    pg.evaluate("()=>{scrollTo(0,0);__t.dchSheet();document.querySelector('[data-dc=phuket]').click()}"); pg.wait_for_timeout(900); print(pg.evaluate("()=>[document.documentElement.classList.contains('dn'),localStorage.dachaTint,document.querySelector('meta[name=theme-color]').content]")); sh()
    b.close(); print(errs[:5]); s=Image.new("RGB",(6*336,2*720),"#888")
    for i,m in enumerate(ims): s.paste(m,((i%6)*336,(i//6)*720))
    s.save(f"{SP}/dnf_{th}.jpg",quality=88)
