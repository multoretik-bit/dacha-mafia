# Дананг: в готовых index.html и dark.css каждый «дачный синий» цвет становится переменной --nN со старым значением, а html.dn подставляет красное.
# Порядок и вес правил не меняются, поэтому Пхукет и остальные дачи выглядят ровно как раньше. Запускать после gen_dark.py. Ручная часть — dn.css
import re,io,colorsys,hashlib,collections,sys
from urllib.parse import quote
from gen_dark import R,S,split,decls,parse,fmt,CR
SK=re.compile(r"#dw\b|\.dw-|\.(?:sq|pc|ck|crd|gm)(?![\w-])|\.gm-|\.(?:g-board|g-dot|gp-took|nd-|sea-|dk-|pk-|mg-|cf-|fm-|fn-|onl-map|gb-|maplibre|bk-|w-|tr-|ny|x-ny|hg|dx-tag|dl\b|pp-m|am-|am\b|am>)|#vGame|#vShron|#vHost|#vNotes|#vCard|\[data-v=\"?(?:game|shron|card|notes|fmplayer)\"?\](?!\))|\.seat|\.role|\.hc-|\.pdark(?!\))|\.lvb|\.rk[bB]|\.cash|\.coin|\.sq-w\b")
NS=re.compile(r":not\([^()]*(?:\([^()]*\))?[^()]*\)")
V=collections.OrderedDict()
def role(k): return "t" if k in("color","fill","stroke","-webkit-text-fill-color","caret-color") else "s" if "shadow" in k or "filter" in k else "b"
def new(c,r,dark):
    h,l,s=colorsys.rgb_to_hls(*[x/255 for x in c[:3]]); h*=360; a=c[3]
    if not 205<=h<=246 or s<.18: return None
    q=lambda H,L,Z:fmt(*[x*255 for x in colorsys.hls_to_rgb(H/360,L,Z)],a)
    if r=="t":
        if dark: return q(8,max(l,.74),.95 if s>.8 or c[2]>250 and l<.85 else .40) if s>.3 and l>.45 else None
        if l<.36 or s<.5: return None               # чернила остаются тёмно-синими, как обводка логотипа
        return q(3,.44 if l<.7 else l,.80 if l<.7 else .95)
    if r=="s" and a>.97:
        if l<.36: return None
        r="b"
    if r=="s": return q(4,min(l,.30),.8) if l<.75 else q(10,l,.9)
    if dark and l<.42 and not(s>.85 and l>.40): return q(352,l*.90,min(s,.80)*.74)   # тёмные поверхности — винные
    if l<.30: return None
    if l>=.80: return q(10,min(l+.005,1),.95)
    if s<.5: return q(8,l,.35)
    return q(4,.50 if l<.62 else l,.79 if l<.62 else .95)
def conv(css,dark):
    st=[0]
    def rule(pre,body):
        p=NS.sub("",pre)
        if SK.search(p): return body
        o=body
        for k,v in decls(body):
            if k.startswith("--") and k not in("--b","--mist","--blue","--u-blue","--u-mist","--soft","--dt","--dm","--db","--sky","--lift","--tb","--tc"): continue
            r="b" if k in("--mist","--soft","--u-mist","--tb") else "s" if k=="--lift" else "t" if k in("--dt","--dm","--db","--tc") else role(k)
            if k in("--b","--blue","--u-blue"): r="b"
            def f(m):
                t=m[0]
                if t.startswith("url("): return t
                if t.startswith("var("):
                    m2=re.match(r"(var\(--[\w-]+\s*,)(.*)\)$",t,re.S)
                    return m2[1]+CR.sub(f,m2[2])+")" if m2 else t
                c=parse(t); n=c and new(c,r,dark)
                if not n: return t
                key=(t.lower(),n)
                if key not in V: V[key]="--n%d"%len(V)
                st[0]+=1; return f"var({V[key]})"
            nv=CR.sub(f,v)
            if nv!=v:
                i=o.find(v,max(0,o.find(k))); assert i>=0,(pre[:60],k,v[:60])
                o=o.replace(v,nv) if o.count(v)==1 else re.sub(r"(?<![\w-])("+re.escape(k)+r"\s*:\s*)"+re.escape(v),lambda m:m[1]+nv,o)
        return o
    def walk(css):
        out=[];pos=0
        for pre,body in split(css):
            i=css.index("{"+body+"}",pos); out.append(css[pos:i+1])
            if pre.startswith("@"): out.append(walk(body) if re.match(r"@(media|supports|container|layer)",pre) else body)
            else: out.append(rule(pre,body))
            pos=i+1+len(body)
        return "".join(out)+css[pos:]
    # комментарии прячем, чтобы кавычки в них не мешали разбору
    C=[]; css=re.sub(r"/\*.*?\*/",lambda m:(C.append(m[0]),f"\x01{len(C)-1}\x02")[1],css,flags=re.S)
    css=walk(css); return re.sub("\x01(\\d+)\x02",lambda m:C[int(m[1])],css),st[0]
def svg(w,h,b): return "url(\"data:image/svg+xml,"+quote(f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}'>{b}</svg>",safe="=:/' ")+"\")"
# чешуя дракона с Моста Дракона вместо ромбов
def scale(w,c,o,sw,o2):
    r=w/2; a=lambda q,ww,x,y:f"M{x-q:g} {y:g}a{q:g} {q:g} 0 0 0 {2*q:g} 0"
    big="".join(a(r,w,x,y) for x,y in((r,0),(0,r),(w,r),(r,w))); sm="".join(a(r*.52,w,x,y) for x,y in((r,0),(0,r),(w,r),(r,w)))
    return svg(w,w,f"<g fill='none' stroke='{c}' stroke-linecap='round'><path d='{big}' stroke-width='{sw}' stroke-opacity='{o}'/><path d='{sm}' stroke-width='{sw}' stroke-opacity='{o2}'/></g>")
def fade(c,t=36,solid=84,rows=4):
    b=f"<path d='M0 0h{t}v{solid}H0z' fill='{c}'/>"
    for i in range(rows+1):
        q=t/2*(1-i/(rows+1.0))**.85
        for x in ([0,t] if i%2==0 else [t/2]): b+=f"<circle cx='{x:g}' cy='{solid+i*t*.42:.1f}' r='{q:.1f}' fill='{c}'/>"
    return svg(t,int(solid+rows*t*.42+t/2),b),int(solid+rows*t*.42+t/2)
if __name__=="__main__":
    p=R+"/index.html"; s=io.open(p,encoding="utf-8",newline="").read(); assert "html.dn" not in s
    i=s.index('<style id="mainCss">')+20; j=s.index("</style>",i); a,n1=conv(s[i:j],False)
    d=io.open(R+"/dark.css",encoding="utf-8",newline="").read(); b,n2=conv(d,True)
    f,fh=fade("#E22B22"); man=io.open(S+"/dn.css",encoding="utf-8").read().replace("%%DIA%%",scale(56,"#FFD36B",.34,2,.2)).replace("%%DIAW%%",scale(56,"#fff",.26,2,.16)).replace("%%PG%%",scale(72,"#F7B7AC",.30,2,.0)).replace("%%PGD%%",scale(72,"#FF9C8C",.10,2,.0)).replace("%%FADE%%",f).replace("%%FH%%",str(fh))
    man,dk=man.split("/*DARK*/")
    root=":root{"+";".join(f"{v}:{k[0]}" for k,v in V.items())+"}\nhtml.dn:not([data-v=\"game\"]):not([data-v=\"card\"]):not([data-v=\"notes\"]):not([data-v=\"shron\"]):not([data-v=\"host\"]){"+";".join(f"{v}:{k[1]}" for k,v in V.items())+"}\n"
    s=s[:i]+"\n/* собрано gen_dn.py: цвета, которые меняются в Дананге */\n"+root+a+"\n"+man+s[j:]; b+="\n"+dk
    io.open(R+"/dark.css","w",encoding="utf-8",newline="\n").write(b); old=re.search(r'V = "([0-9a-f]{8})"',s)[1]; s=s.replace(old,hashlib.md5(b.encode()).hexdigest()[:8])
    io.open(p,"w",encoding="utf-8",newline="\n").write(s); print("дананг: переменных",len(V),"замен",n1,n2,"css",len(root)+len(man))
    if len(sys.argv)>1: print("\n".join(f"{v} {k[0]} -> {k[1]}" for k,v in V.items()))
