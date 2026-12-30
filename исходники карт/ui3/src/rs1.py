import sys; from rsb import *
role,th=sys.argv[1],sys.argv[2]; seen=len(sys.argv)<4
with sync_playwright() as p:
    b,pg,errs=start(p,role,theme=th,session=role!="newbie",seen=seen)
    pg.wait_for_timeout(1200); pg.screenshot(path=f"{SP}/rs_{role}_{th}_1.png"); pg.wait_for_timeout(5500); pg.screenshot(path=f"{SP}/rs_{role}_{th}_2.png")
    pg.wait_for_timeout(1500); pg.screenshot(path=f"{SP}/rs_{role}_{th}_full.png",full_page=True)
    print("\n".join(pg.evaluate("()=>window.__LOG"))); print("RPC",pg.evaluate("()=>{const c={};RP.forEach(n=>c[n]=(c[n]||0)+1);return JSON.stringify(c)}")); print("ошибки",errs[:10]); b.close()
