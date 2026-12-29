(function(){
var K='mimikara-n3n1',S;try{S=JSON.parse(localStorage.getItem(K))||{}}catch(e){S={}}S.done=S.done||{};S.mark=S.mark||{};
function $(i){return document.getElementById(i)}
// memorize mode
var m=$('memo');if(m)m.onchange=function(){document.body.classList.toggle('memo',m.checked)};
document.addEventListener('click',function(e){var l=e.target.closest('.line');if(l&&document.body.classList.contains('memo')&&!e.target.closest('.say'))l.classList.toggle('show')});
var hk=$('hideKana');if(hk)hk.onchange=function(){document.body.classList.toggle('hidekana',hk.checked)};
// play all
var jv=null;function voice(){var v=speechSynthesis.getVoices().filter(function(x){return/^ja/i.test(x.lang)});jv=v.find(function(x){return/Kyoko|O-ren|Google/.test(x.name)})||v[0]||null}
if('speechSynthesis'in window){voice();speechSynthesis.addEventListener('voiceschanged',voice)}
var queue=[],cur=null;function next(){if(cur)cur.classList.remove('playing');cur=queue.shift();if(!cur)return;cur.classList.add('playing');cur.scrollIntoView({block:'center',behavior:'smooth'});
 var u=new SpeechSynthesisUtterance(cur.querySelector('.say').dataset.say);u.lang='ja-JP';u.rate=.9;if(jv)u.voice=jv;u.onend=function(){setTimeout(next,350)};speechSynthesis.speak(u)}
function stop(){queue=[];speechSynthesis.cancel();if(cur)cur.classList.remove('playing');cur=null}
document.addEventListener('click',function(e){var b=e.target.closest('[data-playall]');if(!b)return;stop();
 var scope=b.dataset.playall==='all'?document:b.closest('.slide');queue=[].slice.call(scope.querySelectorAll('.slide .line'));next()});
var sa=$('stopAll');if(sa)sa.onclick=stop;
// timer
var t0=0,acc=0,iv=null,lastLap=0;function el(){return acc+(t0?Date.now()-t0:0)}function fmt(ms){var s=Math.floor(ms/1000);return Math.floor(s/60)+':'+('0'+s%60).slice(-2)}
if($('tStart')){$('tStart').onclick=function(){if(t0){acc+=Date.now()-t0;t0=0;clearInterval(iv);this.textContent='Tiếp tục'}else{t0=Date.now();iv=setInterval(function(){$('clock').textContent=fmt(el())},250);this.textContent='Tạm dừng'}};
 $('tLap').onclick=function(){var now=el(),li=document.createElement('li');li.textContent=fmt(now)+'  (+'+fmt(now-lastLap)+')';lastLap=now;$('laps').appendChild(li)};
 $('tReset').onclick=function(){t0=0;acc=0;lastLap=0;clearInterval(iv);$('clock').textContent='0:00';$('laps').innerHTML='';$('tStart').textContent='Bắt đầu'}}
// random question
var r=$('rand');if(r)r.onclick=function(){var c=document.querySelectorAll('.qa');if(!c.length)return;document.querySelectorAll('.qa.flash').forEach(function(x){x.classList.remove('flash')});
 var q=c[Math.floor(Math.random()*c.length)];q.querySelector('details').open=false;q.classList.add('flash');q.scrollIntoView({block:'center',behavior:'smooth'});var s=q.querySelector('.ex .say');if(s)s.click()};
// pitch index stats
if(document.body.dataset.page==='pindex'){var lis=document.querySelectorAll('li[data-day]'),n=0,nx=null;lis.forEach(function(li){var d=S.done[li.dataset.day];li.classList.toggle('done',!!d);if(d)n++;else if(!nx)nx=li});if(nx)nx.classList.add('next');
 $('pDone').textContent=n+'/'+lis.length;var ok=0,no=0;Object.keys(S.mark).forEach(function(k){if(/^qa/.test(k)){if(S.mark[k]==='ok')ok++;else no++}});$('pQa').textContent=ok;$('pNo').textContent=no;
 var p=Math.ceil((new Date(2027,1,14)-new Date().setHours(0,0,0,0))/864e5);$('pLeft').textContent=p>=0?p:'✓'}
})();
