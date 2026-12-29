import io
from urllib.parse import quote
# узор «ромбы растворяются»: сплошное золото сверху, ниже ромбы уменьшаются и пропадают на белом
def fade(solid,rows,t=36,c="#FFC533"):
    h=t/2; H=int(solid+rows*h+h); p=[f"<path d='M0 0h{t}v{solid}H0z' fill='{c}'/>"]
    for i in range(rows+1):
        s=h*(1-i/(rows+.5))**.8+(.6 if i==0 else 0); y=solid+i*h; xs=[0,t] if i%2==0 else [h]
        for x in xs: p.append(f"<path d='M{x} {y-s:.1f}l{s:.1f} {s:.1f}-{s:.1f} {s:.1f}-{s:.1f}-{s:.1f}z' fill='{c}'/>")
    return "url(\"data:image/svg+xml,"+quote(f"<svg xmlns='http://www.w3.org/2000/svg' width='{t}' height='{H}'>"+"".join(p)+"</svg>",safe="=:/' ")+"\")",H
A,HA=fade(74,5); 
css=io.open("ui3v2.css",encoding="utf-8").read().replace("%%FADE%%",A).replace("%%FH%%",str(HA))
io.open("ui3.css","w",encoding="utf-8",newline="\n").write(css); print(len(css),HA)
