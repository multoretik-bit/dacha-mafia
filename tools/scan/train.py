import numpy as np, glob
L=[np.load(f"f{k}.npz") for k in range(4) if glob.glob(f"f{k}.npz")]; X=np.concatenate([l["X"] for l in L]).astype(np.float32); Y=np.concatenate([l["Y"] for l in L]); v=np.load("f-1.npz"); VX=v["X"].astype(np.float32); VY=v["Y"]
mu=X.mean(0); sd=X.std(0)+1e-3
def nz(a): a=(a-mu)/sd; return a/np.linalg.norm(a,axis=1,keepdims=True)*12
X=nz(X);VX=nz(VX); K=32; n,d=X.shape; rng=np.random.default_rng(0); W=np.zeros((d,K),np.float32); b=np.zeros(K,np.float32); m=[np.zeros_like(W),np.zeros_like(W),np.zeros_like(b),np.zeros_like(b)]; t=0
def P(x): z=x@W+b; z-=z.max(1,keepdims=True); e=np.exp(z); return e/e.sum(1,keepdims=True)
for ep in range(40):
    lr=.003*(1-ep/40)+1e-4
    for i in np.array_split(rng.permutation(n),n//128):
        p=P(X[i]); p[np.arange(len(i)),Y[i]]-=1; gW=X[i].T@p/len(i)+2e-4*W; gb=p.mean(0); t+=1
        for a,g,j in((W,gW,0),(b,gb,2)):
            m[j]=.9*m[j]+.1*g; m[j+1]=.999*m[j+1]+.001*g*g; a-=(lr*(m[j]/(1-.9**t))/(np.sqrt(m[j+1]/(1-.999**t))+1e-8)).astype(np.float32)
p=P(VX); y=p.argmax(1); c=VY<31; print("train",(P(X).argmax(1)==Y).mean(),"val",(y==VY).mean(),"cards",(y[c]==VY[c]).mean())
for th in(.5,.7,.8,.9):
    ac=(y<31)&(p.max(1)>th); print(th,"карта узнана",round(((y==VY)&ac)[c].mean(),4),"перепутана",round(((y!=VY)&ac)[c].mean(),4),"чужое принято",round(ac[~c].mean(),4))
np.savez("head.npz",W=W,b=b,mu=mu,sd=sd)
