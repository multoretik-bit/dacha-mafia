# бот проходит сюжет: проверяем, что каждый шаг выполним и награда выдаётся
from sh import *
import time,sys
A,Z=int(sys.argv[1]),int(sys.argv[2])
with sync_playwright() as p:
    port=serve(); b,pg,er=page(p,port,dpr=1); pg.wait_for_function("window.ready",timeout=40000); time.sleep(.5)
    pg.evaluate(f"W.g.S.story={A}")
    r=pg.evaluate("""async()=>{const g=W.g,S=g.S,ui=g.ui,out=[],wait=t=>new Promise(r=>setTimeout(r,t));const D=await(async()=>0)();
    const go=(x,z)=>{g.scene='world';g.P.x=x;g.P.z=z;g.snap=1;g.w.fill(x,z,false)};
    const hitAll=async(ms,f)=>{const t=performance.now();while(performance.now()-t<ms&&f()){g.S.hp=g.maxHp;let e=[...g.en.values()].filter(e=>!e.dying).sort((a,b)=>Math.hypot(a.x-g.P.x,a.z-g.P.z)-Math.hypot(b.x-g.P.x,b.z-g.P.z))[0];if(e){const k=g.camp;if(!k||Math.hypot(e.x-k.c.x,e.z-k.c.z)<20){g.P.x=e.x+e.rad+1;g.P.z=e.z}}g.fire=1;await wait(60)}g.fire=0};
    for(let i=0;i<15;i++){const s=g.step();if(!s||S.story>window.__z)break;const n=S.story,t0=performance.now();
      if(s.k==='talk'){const q=ui.goal();go(q.x+1.5,q.z+1);await wait(250);const u=g.nearest();if(!u)out.push('no use '+s.v);else u.fn();await wait(150);ui.shut()}
      if(s.k==='get'){for(let k=0;k<14&&S.story===n;k++){let b=null,bd=1e9;const c=g.w;const M=window.__pr();for(const p of M)if(!p.hid&&/palm|tree/.test(p.t)){const d=Math.hypot(p.x-g.P.x,p.z-g.P.z);if(d<bd){bd=d;b=p}}go(b.x+1.2,b.z);for(let j=0;j<30&&!b.hid;j++){g.fire=1;await wait(60)}g.fire=0;await wait(900)}}
      if(s.k==='craft'){const r=window.__rc.find(r=>r.id===s.v);out.push('could craft '+s.v+': '+(g.can(r.need)?'yes':'no '+JSON.stringify(S.inv)));for(const[k,v]of Object.entries(r.need))if(g.has(k)<v)g.give(k,v,true);g.craft(r)}
      if(s.k==='kill'){const q=g.npcs[0];go(q.x+30,q.z-8);await hitAll(14000,()=>S.story===n)}
      if(s.k==='place'){g.goHome();g.P.x=4005;g.P.z=4;g.P.r=0;g.place('chair');await wait(120);g.placeOk()}
      if(s.k==='wave'){const q=ui.goal();go(q.x,q.z+2);g.S.lv=8;await wait(200);g.startCamp(q);await hitAll(32000,()=>S.story===n);g.endCamp()}
      if(s.k==='boss'){g.S.own.gold=1;g.equip('gold');g.S.lv=45;const q=g.arena[s.v];go(q.x+3,q.z+3);await wait(900);await hitAll(9000,()=>S.story===n)}
      if(s.k==='house'){g.goHome();for(const[k,v]of Object.entries({wood:30,leaf:30,bamboo:15}))g.give(k,v,true);g.give('pearl',200,true);out.push('up '+g.upHouse())}
      if(s.k==='visit'){const q=ui.goal();go(q.x,q.z+4);await wait(1300)}
      await wait(120);out.push(`${n} ${s.k} ${s.v||''} ${S.story>n?'OK':'FAIL'} ${Math.round(performance.now()-t0)}ms`);if(S.story===n)break}
    return {out,lv:S.lv,pearl:S.pearl,inv:S.inv,kills:S.st.kills,size:JSON.stringify(S).length}}""") if not pg.evaluate("window.__z=%d,window.__pr=()=>W.__props,window.__rc=W.__rec,!W.__props"%Z) else "нет доступа к props"
    print(r if isinstance(r,str) else "\n".join(r["out"])+f"\n{ {k:v for k,v in r.items() if k!='out'} }"); print("ERR",[e for e in er if "404" not in e][:5],pg.evaluate("errs")[:3]); b.close()
