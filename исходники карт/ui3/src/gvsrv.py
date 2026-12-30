import threading,http.server,functools,io,prof_base
from hm import SP
R="C:/Users/ТИВИЩКА/Documents/DACHA MAFIA"
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def translate_path(s,p): return SP+"/harness.html" if p.startswith("/__h") else super().translate_path(p)
    def do_GET(s):
        if s.path.startswith("/__h"):
            d=io.open(SP+"/harness.html",encoding="utf-8").read().replace('<base href="file:///C:/Users/ТИВИЩКА/Documents/DACHA MAFIA/">','').encode(); s.send_response(200); s.send_header("content-type","text/html; charset=utf-8"); s.send_header("content-length",str(len(d))); s.end_headers(); s.wfile.write(d)
        else: super().do_GET()
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Q,directory=R)); srv.handle_error=lambda *a:None; threading.Thread(target=srv.serve_forever,daemon=True).start()
def boot(p,w,h):
    b=p.chromium.launch(channel="chrome",headless=True,args=["--use-angle=d3d11","--enable-gpu","--ignore-gpu-blocklist"]); pg=b.new_page(viewport={"width":w,"height":h},device_scale_factor=2,has_touch=True); pg.set_default_timeout(9000); errs=[]
    if __import__("os").environ.get("DK"): pg.add_init_script("try{localStorage.setItem('dachaTheme','dark')}catch{}")
    pg.on("pageerror",lambda e:errs.append(str(e)[:300])); pg.on("console",lambda m:errs.append(m.text[:200]) if m.type in("error","warning") and "giv" in m.text else None)
    pg.route("**/*supabase.co/**",prof_base.route); pg.goto(f"http://127.0.0.1:{srv.server_port}/__h",timeout=45000); pg.wait_for_timeout(1500)
    pg.evaluate("(P)=>{const t=window.__t;t.setMe({...P[0]});t.setPeople(P);t.sb.rpc=%s;t.coinApply({balance:1640,tomatoes:12,owned:[],world:{today:60,cap:200}});document.querySelectorAll('.veil, #blk, .ad, .dx-gate').forEach(x=>x.remove());}"%prof_base.RPC,prof_base.PEOPLE); return b,pg,errs
