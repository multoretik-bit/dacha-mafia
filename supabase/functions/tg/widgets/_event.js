var W=window.TelegramWidget,s={},busy=0,first=1,sure=0,
C=['#0A3BFF','#E3263A','#F27A1A','#14903F','#8A3FD6','#0B1B4D'];
function esc(t){return String(t==null?'':t).replace(/[&<>"']/g,function(c){return'&#'+c.charCodeAt(0)+';'})}
function draw(){
var n=s.n|0,w=s.w||[],dis=busy?' disabled':'',ev=s.k=='c',
h='<div class="r"><div class="pl"><svg viewBox="0 0 24 24"><path fill="#E3263A" d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7z"/><circle cx="12" cy="9" r="2.600" fill="#fff"/></svg><span>'+esc(s.p||'место уточняется')+'</span></div><b>'+esc(s.c)+'</b></div><div class="w">'+w.map(function(x,i){return'<i style="background:'+C[(x.charCodeAt(0)+i)%6]+'">'+esc(Array.from(x)[0])+'</i>'}).join('')+'<span'+(w.length?'':' class="z"')+'>'+(n?(n>w.length&&w.length?'+'+(n-w.length)+' · ':'')+'идут '+n:'пока никто не записался')+'</span></div>';
if(s.x)h+='<div class="q">'+esc(s.x)+'</div>';
else if(!s.me)h+='<button class="go" onclick="ask(\'j\')"'+dis+'>'+(busy?'Записываю…':ev?'Я буду':'Я играю')+'</button>';
else if(sure)h+='<div class="q">Отменить запись?</div><div class="y"><button class="gr" onclick="back()">Остаюсь</button><button class="rd" onclick="ask(\'u\')"'+dis+'>Отменить</button></div>';
else{h+='<div class="j"><div class="me">'+(ev?'ты идёшь':'ты играешь')+' ✓</div><button class="gr" onclick="leave()">не смогу</button></div>';
if(!s.np)h+='<div class="q">Придёшь не один?</div><div class="p">'+[0,1,2,3].map(function(i){return'<button'+((s.pl|0)==i?' class="on"':'')+' onclick="ask(\''+i+'\')"'+dis+'>'+(i?'+'+i:'один')+'</button>'}).join('')+'</div>'}
if(s.m)h+='<div class="m">'+esc(s.m)+'</div>';
var c=document.getElementById('c');c.className='s'+(first?' in':'');c.innerHTML=h;first=0;head()}
function load(x){try{var o=JSON.parse(x);if(o&&o.q)s=o}catch(e){}draw()}
function leave(){sure=1;draw()}
function back(){sure=0;draw()}
function ask(op){if(busy||!s.q)return;busy=1;sure=0;s.m='';draw();try{W.HapticFeedback.impactOccurred('light')}catch(e){}
W.request(s.q+':'+op).then(function(a){busy=0;if(a&&a.result)load(a.result);else draw()},function(e){busy=0;s.m=e&&e.code=='RATE_LIMITED'?'Не так быстро':'Не получилось — открой приложение';draw()})}
W.onEvent('chatDataChanged',function(){if(!busy)load(W.chatData)});
load(W.chatData);
if(s.q&&!s.x)W.request(s.q+':r').then(function(a){if(a&&a.result&&!busy)load(a.result)},function(){});
