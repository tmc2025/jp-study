(function(){
var K='mimikara-n3n1',S;try{S=JSON.parse(localStorage.getItem(K))||{}}catch(e){S={}}S.done=S.done||{};S.mark=S.mark||{};
function save(){localStorage.setItem(K,JSON.stringify(S))}
var page=document.body.dataset.page;
// file:// -> YouTube lỗi 153 (thiếu Referer). Thử chuyển sang localhost; không được thì thay iframe bằng link mở YouTube.
if(location.protocol==='file:'){var i=location.pathname.indexOf('/jp_study_plan/');
 if(i>=0){var to='http://localhost:47213'+location.pathname.slice(i+'/jp_study_plan'.length)+location.hash,img=new Image();
  img.onload=function(){location.replace(to)};img.onerror=function(){fb()};img.src='http://localhost:47213/mimikara/assets/ping.gif?'+Date.now()}else fb()}
function fb(){var y=document.getElementById('yt');if(!y)return;var m=y.src.match(/embed\/([^?]+)\?start=(\d+)/);if(!m)return;
 var a=document.createElement('a');a.href='https://www.youtube.com/watch?v='+m[1]+'&t='+m[2]+'s';a.target='_blank';a.className='ytfb';
 a.innerHTML='<img src="https://i.ytimg.com/vi/'+m[1]+'/hqdefault.jpg" alt=""><span>▶ Mở video trên YouTube<br><small>Muốn xem nhúng: nhấp đúp Mo_trang_hoc.command</small></span>';
 y.replaceWith(a);document.addEventListener('click',function(e){var j=e.target.closest('.jump');if(j){e.preventDefault();e.stopImmediatePropagation();window.open('https://www.youtube.com/watch?v='+j.dataset.id+'&t='+j.dataset.t+'s','_blank')}},true)}
// furigana toggle
var f=document.getElementById('furi');if(f){f.checked=S.furi!==false;document.body.classList.toggle('nofuri',!f.checked);f.onchange=function(){S.furi=f.checked;save();document.body.classList.toggle('nofuri',!f.checked)}}
// speech
var jv=null;function pick(){var v=speechSynthesis.getVoices().filter(function(x){return/^ja/i.test(x.lang)});jv=v.find(function(x){return/Kyoko|O-ren|Google/.test(x.name)})||v[0]||null}
if('speechSynthesis'in window){pick();speechSynthesis.onvoiceschanged=pick}
document.addEventListener('click',function(e){
 var b=e.target.closest('.say');if(b){e.stopPropagation();speechSynthesis.cancel();var u=new SpeechSynthesisUtterance(b.dataset.say);u.lang='ja-JP';u.rate=.9;if(jv)u.voice=jv;speechSynthesis.speak(u);return}
 var m=e.target.closest('[data-mark]');if(m){var it=m.closest('[data-item]'),id=it.dataset.item,v=m.dataset.mark;S.mark[id]=S.mark[id]===v?undefined:v;if(!S.mark[id])delete S.mark[id];save();paint();return}
 var j=e.target.closest('.jump');if(j){document.getElementById('yt').src='https://www.youtube-nocookie.com/embed/'+j.dataset.id+'?start='+j.dataset.t+'&autoplay=1&rel=0';return}
 var fl=e.target.closest('.flip');if(fl&&!e.target.closest('a'))fl.classList.toggle('open');
});
function paint(){document.querySelectorAll('.card[data-item],.vrow[data-item]').forEach(function(el){var v=S.mark[el.dataset.item];el.classList.toggle('ok',v==='ok');el.classList.toggle('no',v==='no')})}
paint();
var dc=document.querySelector('[data-done]');if(dc){dc.checked=!!S.done[dc.dataset.done];dc.onchange=function(){if(dc.checked)S.done[dc.dataset.done]=Date.now();else delete S.done[dc.dataset.done];save()}}
if(page==='index'){
 var lis=document.querySelectorAll('li[data-day]'),next=null,n=0;
 lis.forEach(function(li){var d=S.done[li.dataset.day];li.classList.toggle('done',!!d);if(d)n++;else if(!next)next=li});
 if(next){next.classList.add('next');document.getElementById('cta').href=next.querySelector('a').getAttribute('href');document.getElementById('sNext').textContent=next.querySelector('.dn').textContent.replace('Ngày ','#')}
 document.getElementById('sDone').textContent=n+'/'+window.NDAYS;
 var p=Math.ceil((new Date(2027,1,14)-new Date().setHours(0,0,0,0))/864e5);document.getElementById('sPitch').textContent=p>=0?p:'✓';
 var w=Object.keys(S.mark).filter(function(k){return S.mark[k]==='no'&&ITEMS[k]}).sort(),ul=document.getElementById('weakList');
 document.getElementById('sNo').textContent=w.length;
 ul.innerHTML=w.length?w.map(function(k){var it=ITEMS[k],d=('0'+it[0]).slice(-2);return'<li><a href="days/day'+d+'.html">Ngày '+it[0]+'</a> · <b>'+it[1]+'</b> — '+it[2]+'</li>'}).join(''):'<li class="muted">Chưa có mục nào. Tuyệt!</li>';

 var today=new Date();today.setHours(0,0,0,0);var ph={};
 document.querySelectorAll('.c[data-date]').forEach(function(c){var d=new Date(c.dataset.date+'T00:00:00');if(+d===+today)c.classList.add('today');
  var k=c.dataset.key;if(!k)return;var lv=c.classList.contains('P')?'P':(c.classList.contains('N3')?'N3':c.classList.contains('N2')?'N2':'N1');ph[lv]=ph[lv]||[0,0];ph[lv][1]++;
  if(S.done[k]){c.classList.add('done');ph[lv][0]++}else if(d<today)c.classList.add('late')});
 document.querySelectorAll('.bar').forEach(function(b){var v=ph[b.dataset.ph]||[0,0];b.querySelector('.fillb').style.width=(v[1]?100*v[0]/v[1]:0)+'%';b.querySelector('small').textContent=v[0]+'/'+v[1]+' ngày'});
 document.getElementById('reset').onclick=function(){if(confirm('Xoá toàn bộ tiến độ?')){localStorage.removeItem(K);location.reload()}};
}
})();
