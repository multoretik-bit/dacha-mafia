# решение запроса: деньги, отказ ивента с вопросом
q("()=>{__t.sb.__r=[];const o=__t.sb.rpc.bind(__t.sb);__t.sb.rpc=(n,a)=>{__t.sb.__r.push([n,a]);return Promise.resolve({data:{ok:true},error:null})}}")
print("тост/кнопки", q("()=>[...document.querySelectorAll('.nq-b button')].map(b=>b.textContent+'|'+Math.round(b.getBoundingClientRect().height)+'|'+(b.scrollWidth>b.clientWidth+1))"))
pg.click('[data-rq="t2"][data-ok="1"]'); w(500); ok("подтверждение ушло", q("()=>__t.sb.__r.some(r=>r[0]=='pay_decide'&&r[1].tx=='t2'&&r[1].ok===true)"), q("()=>JSON.stringify(__t.sb.__r)"))
w(500); pg.click('[data-cerq][data-ok="0"]'); w(500); ok("спросил перед отказом", q("()=>[...document.querySelectorAll('.veil')].some(v=>/Отклонить ивент/.test(v.textContent))")); f=f"{SP}/nfs_{T}_ask.png"; pg.screenshot(path=f); fs.append(f)
q("()=>[...document.querySelectorAll('.veil button')].find(b=>b.textContent.trim()=='Отклонить').click()"); w(600); ok("отказ ушёл", q("()=>INV.some(b=>b.action=='cevent_decide'&&b.ok===false)"), q("()=>JSON.stringify(INV)"))
