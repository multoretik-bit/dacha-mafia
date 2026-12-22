import sys,http.server,threading,functools,os
from playwright.sync_api import sync_playwright
R=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..",".."))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve():
    s=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(H,directory=R)); threading.Thread(target=s.serve_forever,daemon=True).start(); return s.server_port
O=os.path.dirname(os.path.abspath(__file__))
def page(p,port,w=390,h=844,q="",dpr=2):
    b=p.chromium.launch(channel="chrome",headless=True,args=["--use-angle=d3d11","--ignore-gpu-blocklist","--enable-gpu"]); c=b.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,has_touch=True); pg=c.new_page(); er=[]
    pg.on("pageerror",lambda e:er.append(str(e))); pg.on("console",lambda m:er.append(m.text) if m.type in("error","warning") else None)
    from urllib.parse import quote
    pg.goto(f"http://127.0.0.1:{port}/"+quote("исходники карт/world/out/demo.html")+q); return b,pg,er
