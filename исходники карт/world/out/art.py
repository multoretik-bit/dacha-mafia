from sh import *
import base64,io
from PIL import Image,ImageFilter,ImageChops
with sync_playwright() as p:
    port=serve(); b=p.chromium.launch(channel="chrome",headless=True,args=["--use-angle=d3d11"]); pg=b.new_page(); pg.goto(f"http://127.0.0.1:{port}/README.md"); pg.set_content("<body></body>"); pg.add_script_tag(path=O+"/art.js"); u=pg.evaluate("art()"); b.close()
im=Image.open(io.BytesIO(base64.b64decode(u.split(",")[1]))).convert("RGBA"); im=im.crop(im.getbbox()); k=12; o=Image.new("RGBA",(im.width+4*k,im.height+4*k)); o.paste(im,(2*k,2*k)); a=o.split()[3].point(lambda v:255 if v>90 else 0); m=a
for _ in range(k//3): m=m.filter(ImageFilter.MaxFilter(7))
m=m.filter(ImageFilter.GaussianBlur(1.2)); w=Image.new("RGBA",o.size,(255,255,255,0)); w.paste((255,255,255,255),(0,0),m); w.alpha_composite(o); w=w.crop(w.getbbox()); w.thumbnail((1000,1000),Image.LANCZOS); w.save(R+"/world/icon.webp",quality=88); print(w.size); q=Image.new("RGBA",w.size,"#0A3BFF"); q.alpha_composite(w); q.convert("RGB").save(O+"/icon.png")
