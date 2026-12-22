import sys,json
from sh import *
def main(jobs):
    if not os.environ.get('NOB'): os.system(f'cd "{O}/.." && npx esbuild src/view.js --bundle --format=esm --outfile=out/view.js --log-level=warning')
    open(O+"/view.html","w").write('<!doctype html><meta charset=utf8><style>@font-face{font-family:Unbounded;font-weight:200 900;src:url(/fonts/unbounded.woff2)}body{margin:0;font-family:Unbounded}</style><b style="position:absolute;left:-999px">dacha</b><body><script type=module src=view.js></script>')
    with sync_playwright() as p:
        port=serve(); b=p.chromium.launch(channel="chrome",headless=True,args=["--use-angle=d3d11","--ignore-gpu-blocklist","--enable-gpu"])
        for name,names,o in jobs:
            pg=b.new_page(viewport={"width":1600,"height":1400}); er=[]; pg.on("pageerror",lambda e:er.append(str(e))); pg.on("console",lambda m:er.append(m.text[:600]) if m.type=="error" else None)
            pg.goto(f"http://127.0.0.1:{port}/"+__import__("urllib.parse").parse.quote("исходники карт/world/out/view.html")); 
            try:
                pg.wait_for_function("window.vready",timeout=15000); r=pg.evaluate("([n,o])=>sheet(n,o)",[names,o]); pg.locator("canvas").screenshot(path=f"{O}/v_{name}.png"); print(name,r,er[:3])
            except Exception as e: print(name,"FAIL",str(e)[:300],er[:3])
            pg.close()
        b.close()
if __name__=="__main__": main(json.loads(sys.argv[1]))
