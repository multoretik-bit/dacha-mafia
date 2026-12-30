import re,collections
s=open("C:/Users/ТИВИЩКА/Documents/DACHA MAFIA/index.html",encoding="utf-8").read()
new="".join(open(f,encoding="utf-8").read()+"\n" for f in ("soc.js","soc3.js","veh_names.js","soc4.js","soc2.js","evc.js","dlogo.js","rkc.js","onl.js","evh.js","evm.js","globe.js","games.js","rank.js","mafp.js","mafo.js") if __import__("os").path.exists(f))
def names(t):
    r=[]
    for l in t.split("\n"):
        m=re.match(r"^  ?(?: )?(const|let|var|function|async function)\s+(.*)",l)
        if not m: continue
        if "function" in m[1]: r.append(re.match(r"\w+",m[2])[0]); continue
        r.append(re.match(r"[\w$]+",m[2])[0] if re.match(r"[\w$]+",m[2]) else "")
        # запятые верхнего уровня
        d=0;q=None;body=m[2]
        for i,c in enumerate(body):
            if q:
                if c==q and body[i-1]!="\\":q=None
                continue
            if c in "\"'`":q=c
            elif c in "([{":d+=1
            elif c in ")]}":d-=1
            elif c=="," and d==0:
                k=re.match(r"\s*([\w$]+)\s*(=[^=]|,|;|$)",body[i+1:])
                if k:r.append(k[1])
    return r
n=collections.Counter(names(new)); a=collections.Counter(names(s))
print([k for k in n if a[k]>1 or n[k]>1])
