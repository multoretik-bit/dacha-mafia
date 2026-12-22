import sys
from sh import *
import time
sz={"land":(844,390),"small":(360,560),"pad":(820,1180)}[sys.argv[1]]
with sync_playwright() as p:
    port=serve(); b,pg,er=page(p,port,*sz,dpr=1); pg.wait_for_function("window.W&&W.g&&W.g.started",timeout=40000); time.sleep(1.2)
    n=sys.argv[1]; pg.screenshot(path=f"{O}/s_{n}0.png")
    if pg.locator(".dw-mk").count(): pg.click(".dw-mk [data-ok]"); time.sleep(.5)
    pg.evaluate("W.g.goOut('home');W.g.P.x+=2"); time.sleep(.8); pg.screenshot(path=f"{O}/s_{n}1.png")
    for i,a in enumerate(["bag","people"]):
        pg.click(f'[data-a="{a}"]'); time.sleep(.5); pg.screenshot(path=f"{O}/s_{n}{i+2}.png"); pg.evaluate("W.back()")
    bad=pg.evaluate("[...document.querySelectorAll('#dw button')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>innerWidth+1||r.left<-1||r.bottom>innerHeight+1)&&!e.closest('.dw-sh')}).map(e=>e.className+e.textContent.slice(0,20))"); print(n,"за краем:",bad,"ERR",er[:3]); b.close()
