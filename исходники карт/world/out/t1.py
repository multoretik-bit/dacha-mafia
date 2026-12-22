from sh import *
import time
with sync_playwright() as p:
    port=serve(); b,pg,er=page(p,port); time.sleep(1.2); pg.screenshot(path=O+"/a0.png"); t=time.time()
    try: pg.wait_for_function("window.ready",timeout=40000)
    except Exception as e: print("not ready",er[:5]); pg.screenshot(path=O+"/a1.png"); raise SystemExit
    print("ready",round(time.time()-t,1)); time.sleep(1.4); pg.screenshot(path=O+"/a1.png")
    pg.evaluate("W.g.travel('naiharn')"); time.sleep(2.2); pg.screenshot(path=O+"/a2.png")
    pg.evaluate("W.g.travel('old')"); time.sleep(2.2); pg.screenshot(path=O+"/a3.png")
    pg.evaluate("W.g.travel('patong')"); time.sleep(2.2); pg.screenshot(path=O+"/a4.png")
    print(pg.evaluate("(async()=>{let n=0,t=performance.now();await new Promise(r=>{const f=()=>{n++;performance.now()-t>2000?r():requestAnimationFrame(f)};f()});const i=W.g.w.r.info.render;return [n/2,i.calls,i.triangles,W.g.en.size,W.g.w.r.getContext().getParameter(37446)]})()"))
    print("ERR",er[:6],pg.evaluate("errs")[:3]); b.close()
