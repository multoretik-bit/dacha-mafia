# тёмная тема: из стилей index.html собирается dark.css — те же правила, только с цветами, переложенными на тёмное. Ручные правки — dark_fix.css
import re,io,colorsys,sys
R="C:/Users/ТИВИЩКА/Documents/DACHA MAFIA"; S="C:/Users/ТИВИЩКА/AppData/Local/Temp/claude/facca66202fec819/b836e148-f081-4d9c-abbd-5d050e98396e/scratchpad"
DT,DM,DB="#EEF2FF","#AEBBE8","#8FAEFF"; NT,NM,NB="#0B1B4D","#3D3A2A","#0A3BFF"
TOK={"--k":"#0B1B4D","--ink":"#0F0F11","--navy-ink":"#071B4D","--u-ink":"#0B1B4D","--navy":"#092F80","--muted":"#5B647A","--soft":"#EEF0F5","--mist":"#F2F5FD","--paper":"#F3F8F8","--card":"#FFFFFF","--u-mist":"#EEF2FB","--bg":"#F4F5F9","--hair":"#ECEEF3","--line":"#D5DDE3","--gray":"#A3ABBD","--blue":"#0033FF","--u-blue":"#0A3BFF","--pm-ink":"#121216"}
def split(css):
    out=[];i=0;n=len(css);st=0;q=None;depth=0;pre=""
    while i<n:
        ch=css[i]
        if q:
            if ch=="\\": i+=2; continue
            if ch==q: q=None
        elif ch in "\"'": q=ch
        elif ch=="{":
            if depth==0: pre=css[st:i].strip(); b=i+1
            depth+=1
        elif ch=="}":
            depth-=1
            if depth==0: out.append((pre,css[b:i])); st=i+1
            elif depth<0: print("лишняя } рядом с:",css[max(0,i-160):i+60].replace("\n"," ")); depth=0; st=i+1
        elif ch==";" and depth==0: st=i+1
        i+=1
    return out
def decls(b):
    L=[];q=None;p=0;st=0;i=0
    while i<=len(b):
        ch=b[i] if i<len(b) else ";"
        if q:
            if ch=="\\": i+=2; continue
            if ch==q: q=None
        elif ch in "\"'": q=ch
        elif ch=="(": p+=1
        elif ch==")": p-=1
        elif ch==";" and p==0:
            d=b[st:i].strip(); st=i+1
            if ":" in d: k,v=d.split(":",1); L.append((k.strip(),v.strip()))
        i+=1
    return L
def parse(c):
    c=c.strip().lower()
    if c in("white",): return (255,255,255,1)
    if c in("black",): return (0,0,0,1)
    if c[0]=="#":
        h=c[1:]
        if len(h) in(3,4): h="".join(x*2 for x in h)
        if len(h) not in(6,8): return None
        return tuple(int(h[i:i+2],16) for i in(0,2,4))+((int(h[6:8],16)/255) if len(h)==8 else 1,)
    m=re.match(r"rgba?\(([^)]*)\)",c)
    if m:
        a=re.split(r"[,\s/]+",m[1].strip())
        try: v=[float(x.strip("%"))*(2.55 if x.endswith("%") else 1) for x in a[:3]]; al=float(a[3].strip("%"))/(100 if a[3].endswith("%") else 1) if len(a)>3 else 1
        except Exception: return None
        return (*v,al)
    return None
def fmt(r,g,b,a=1):
    r,g,b=[max(0,min(255,int(round(x)))) for x in(r,g,b)]
    return "#%02X%02X%02X"%(r,g,b) if a>=.995 else "rgba(%d,%d,%d,%s)"%(r,g,b,("%.3f"%a).rstrip("0").rstrip("."))
def hls(c): return colorsys.rgb_to_hls(*[x/255 for x in c[:3]])
def rgb(h,l,s): return [x*255 for x in colorsys.hls_to_rgb(h,l,s)]
def lum(c):
    f=lambda x:(x/255/12.92) if x/255<=.03928 else ((x/255+.055)/1.055)**2.4
    return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])
def bg(c):   # фон → (новый цвет, вид): dark — стал тёмным, y — светлый яркий остался, v — тёмный яркий остался, None — почти прозрачный
    h,l,s=hls(c); a=c[3]; ch=(max(c[:3])-min(c[:3]))/255
    if a<.06: return None,None
    blue=.5<h<.78
    if l>.80 and (l>.9 or ch<.30 or not blue and ch<.42 and l>.84) :
        if a<.5: return None,None
        if ch<.03 or blue: L=.180+(1-l)*1.05; L=min(L,.33); return (*rgb(.636,L,.56),a),"dark"
        if .08<h<.18: return (*rgb(.636,.33+(1-l)*.25,.50),a),"dark"
        return (*rgb(h,.17+(1-l)*.45,.42),a),"dark"
    if ch<.10 and l>.55:
        if a<.5: return None,None
        return (*rgb(.638,.24+(.8-l)*.3,.36),a),"dark"
    if a<.5: return None,None
    L=lum(c); return None,("y" if (L+.05)/.062>1.05/(L+.05)*1.15 else "v")
def fg(c):
    h,l,s=hls(c); ch=(max(c[:3])-min(c[:3]))/255; a=c[3]
    if a<.35: return fmt(238,242,255,a) if l<.5 else None
    if l>.70: return None
    blue=.52<h<.76
    if ch>.55 and blue and l>.35: return "var(--db,%s)"%DB
    if (blue and l<.36) or ch<.14 and l<.27: return "var(--dt,%s)"%DT if a>.62 else "var(--dm,%s)"%DM
    if (blue and ch<.5) or ch<.16: return "var(--dm,%s)"%DM
    if l<.60:
        if ch>.62 and l>.44: 
            L=max(l,.66)
        else: L=.72
        return fmt(*rgb(h,L,min(1,max(s,.62))),a)
    return None
def bd(c):
    h,l,s=hls(c); ch=(max(c[:3])-min(c[:3]))/255; a=c[3]
    if a<.5: return (fmt(174,187,232,min(.3,a*1.6)) if l<.5 else None)
    if l>.80 and ch<.25: return "#2B3A78" if l<.995 else None
    if ch<.12 and l>.5: return "#3A4A8C"
    return None
def shc(c):
    h,l,s=hls(c); a=c[3]
    if l<.6 and a<.97: return fmt(0,4,28,min(.75,a*1.05+.1))
    return None
CR=re.compile(r"url\((?:\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|[^)]*)\)|var\(--[\w-]+(?:\s*,[^()]*(?:\([^()]*\))?[^()]*)?\)|#[0-9a-fA-F]{3,8}\b|rgba?\([^()]*\)|\b(?:white|black)\b")
def mapv(v,mode):
    kinds=[]
    def f(m):
        t=m[0]
        if t.startswith("url("): return t
        lit=t
        if t.startswith("var("):
            n=re.match(r"var\((--[\w-]+)",t)[1]
            if mode=="fg" and n=="--b": return "var(--db,%s)"%DB
            if n in TOK: lit=TOK[n]
            else:
                if n=="--b": kinds.append("v")
                elif n in("--y","--u-sun"): kinds.append("y")
                elif n=="--pg": pass
                else: kinds.append("?")
                return t
        c=parse(lit)
        if not c: return t
        if mode=="bg":
            r,k=bg(c); 
            if k: kinds.append(k)
            if k=='y' and lum(c)<.40: kinds.append('o')
            elif c[3]<.5 or r is None and c[3]<.06: kinds.append("-")
            return fmt(*r) if r else t
        r={"fg":fg,"bd":bd,"sh":shc}[mode](c); return r or t
    return CR.sub(f,v),kinds
P_BG=("background","background-color","background-image"); P_FG=("color","fill","stroke","-webkit-text-fill-color","caret-color","text-decoration-color")
P_BD=re.compile(r"^(border|outline)(-(top|right|bottom|left|block|inline)(-(start|end))?)?(-color)?$|^column-rule"); P_SH=("box-shadow","text-shadow","filter","-webkit-filter")
HAS=re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|var\(--|\b(?:white|black|transparent|none|inherit|currentColor|unset|initial)\b",re.I)
SKIP=re.compile(r"\.(?:sq|pc|ck|crd|gm)(?![\w-])|\.gm-|\.(?:g-board|g-dot|gp-took)\b|\.nd-(?!stat)|\.sea-(?:ship|c|cells|water|grid)\b|\.dk-(?:card|back|felt|stack|tchip|out|pair|empty|row|lim)\b|\.pk-(?:table|logo|d|bet|bl|pot|street)\b|\.mg-(?:board|c|band|die|mid|card|pawn|deed|flag|pr|cn|h|end)\b|\.mgc\b|\.thm-s|\.evp|#dw\b|\.dw-|#pdw|html\.hw\b|\.th-dark|\.pdark(?!\))|\[data-ph=\"night\"\]|\.poster|\.pr-print|\.ny(?![\w-])|\.ny-(?!list|ppl)|\.tr-snow")
# выбранная кнопка: днём тёмно-синяя, ночью такая же сливается с фоном — делаем ярко-синей
PICKED=re.compile(r"""\[aria-(?:selected|pressed|checked|current)=["']?true["']?\]|\.(?:on|act|sel)(?![\w-])"""); NAVY=re.compile(r"^(?:var\(--(?:k|ink|navy-ink|u-ink)(?:\s*,[^)]*)?\)|#0b1b4d|#071b4d|#0b1a5e|#0f0f11|#092f80)$",re.I)
SKIPOK=re.compile(r":not\(\.(?:pdark|th-dark|hw)\)")
def sels(p):
    out=[];d=0;st=0
    for i,ch in enumerate(p+","):
        if ch in "([": d+=1
        elif ch in ")]": d-=1
        elif ch=="," and d==0: out.append(p[st:i].strip()); st=i+1
    return out
def gen(css):
    o=[]
    for pre,body in split(css):
        if pre.startswith("@"):
            if re.match(r"@(media|supports|container|layer)",pre):
                if "print" in pre: continue
                inn=gen(body)
                if inn: o.append(pre+"{"+"".join(inn)+"}")
            continue
        keep=[x for x in sels(pre) if not SKIP.search(SKIPOK.sub("",x))]
        if not keep: continue
        D=[]; dl=decls(body); own=any(k=="color" for k,_ in dl); kinds=None; imp=""
        for k,v in dl:
            i=""; m=re.search(r"\s*!\s*important\s*$",v)
            if m: i="!important"; v=v[:m.start()]
            if k in P_BG:
                if k!="background-image" and not re.search(r"#|rgb|var\(|white|black|transparent|none|inherit|gradient|unset|initial|url",v): continue
                if k=="background-image" and not HAS.search(v): continue
                nv,kk=mapv(v,"bg"); nv="#0A3BFF" if NAVY.match(v.strip()) and all(PICKED.search(x) for x in keep) else nv; D.append(f"{k}:{nv}{i}"); imp=i
                if k!="background-image" or kk: kinds=(kk,v)
            elif k in P_FG:
                if v.lower() in("none",) and k in("fill","stroke"): D.append(f"{k}:{v}{i}"); continue
                nv,_=mapv(v,"fg"); D.append(f"{k}:{nv}{i}")
            elif P_BD.match(k):
                if not HAS.search(v): 
                    if re.search(r"^0|none",v): D.append(f"{k}:{v}{i}")
                    continue
                nv,_=mapv(v,"bd"); D.append(f"{k}:{nv}{i}")
            elif re.match(r"^border(-\w+)*-(width|style)$",k): D.append(f"{k}:{v}{i}")   # сокращённая запись border выше сбрасывает толщину сторон: повторяем её следом
            elif k in P_SH:
                nv,_=mapv(v,"sh"); D.append(f"{k}:{nv}{i}")
            elif k=="--tb": D.append(f"{k}:{mapv(v,'bg')[0]}")
            elif k=="--tc": D.append(f"{k}:{mapv(v,'fg')[0]}")
        if kinds:
            kk,v=kinds; vis=[x for x in kk if x in "dyv?" or x=="dark"]; mid="o" in kk; kk=[x for x in kk if x!="o"]
            if "dark" in kk: D.append(f"--dt:{DT};--dm:{DM};--db:{DB}")
            elif kk and vis and vis.count("y")*2>=len(vis) and not own and mid: D.append(f"--dt:#fff;--dm:#EEF2FF;--db:#fff")
            elif kk and vis and vis.count("y")*2>=len(vis): D.append(f"--dt:{NT};--dm:{NM};--db:{NB}"+("" if own else ";color:var(--dt)"))
            elif "v" in kk: D.append(f"--dt:#fff;--dm:#DCE5FF;--db:#fff")
            elif not kk and re.match(r"^(none|transparent|0|0 0|inherit)$",v.strip()): D.append("--dt:inherit;--dm:inherit;--db:inherit")
        if D: o.append(", ".join(keep)+"{"+";".join(D)+"}")
    return o
if __name__=="__main__":
    s=io.open(R+"/index.html",encoding="utf-8").read(); css="".join(re.findall(r"<style[^>]*>(.*?)</style>",s,re.S)); css=re.sub(r"/\*.*?\*/","",css,flags=re.S)
    o=gen(css); fix=io.open(S+"/dark_fix.css",encoding="utf-8").read(); out="/* собрано gen_dark.py, руками не править */\n"+"\n".join(o)+"\n"+fix
    io.open(R+"/dark.css","w",encoding="utf-8",newline="\n").write(out); import hashlib; h=hashlib.md5(out.encode()).hexdigest()[:8]; assert s.count("__DV__")==1; io.open(R+"/index.html","w",encoding="utf-8",newline="\n").write(s.replace("__DV__",h)); print("dark.css",len(out)//1024,"КБ, правил",len(o))
