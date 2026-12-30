# большие балансы: в шапке и на страничках. python bal.py W H T
import sys,io
src=io.open("soc.py",encoding="utf8").read().split("with sync_playwright() as p:")[0]
exec(src)
with sync_playwright() as p:
    b,pg,errs=launch(p,"rich",W,H); pg.evaluate(SEED); pg.wait_for_timeout(2200); fs=[]; q=lambda j,*a:pg.evaluate(j,*a); w=pg.wait_for_timeout
    for n in (0,99999,970000,1234567):
        q("n=>{__t.coin.d={...__t.coin.d,balance:n};__t.coin.loaded=true;__t.go('hub')}",n); w(900)
        f=f"{SP}/bal_{T}_{n}h.png"; pg.screenshot(path=f,clip={"x":0,"y":0,"width":W,"height":170}); fs.append(f)
        r=q("()=>{const o=[];const B=[...document.querySelectorAll('.sq-w,.eh-h button,.eh-l,[data-sqb]')].filter(e=>e.offsetWidth&&e.getBoundingClientRect().top<150).map(e=>[e,e.getBoundingClientRect()]);for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){const[a,x]=B[i],[c,y]=B[j];if(a.contains(c)||c.contains(a))continue;if(x.left<y.right-1&&y.left<x.right-1&&x.top<y.bottom-1&&y.top<x.bottom-1)o.push(a.className+'×'+c.className)}return o}"); print(n,"шапка наложения",r,q("()=>document.querySelector('.sq-w b').textContent"))
        q("()=>__t.go('profile','u1')"); w(900); f=f"{SP}/bal_{T}_{n}p.png"; pg.screenshot(path=f,clip={"x":0,"y":0,"width":W,"height":340}); fs.append(f)
        print("   страничка",q("()=>{const a=document.querySelector('.pp-ps').getBoundingClientRect(),b=document.querySelector('.pp-c').getBoundingClientRect(),v=document.querySelector('.pp-av').getBoundingClientRect();return [a.left>=v.right-2,a.right<=b.left,b.right<innerWidth-4,document.querySelector('.pp-c b').textContent]}"))
    ims=[Image.open(f).convert("RGB") for f in fs]; c=4; W0=ims[0].width; H0=max(i.height for i in ims); o=Image.new("RGB",(4*(W0+12),2*(H0+12)),"#777")
    for i,m in enumerate(ims): o.paste(m,((i//2)*(W0+12),(i%2)*(ims[0].height+12)))
    o.resize((o.width*2//3,o.height*2//3)).save(f"{SP}/bal_{T}.jpg",quality=88); print("ERR",errs[:4]); b.close()
