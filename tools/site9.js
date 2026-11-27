(function(){
  var d=document, root=d.documentElement;
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var small=matchMedia('(max-width: 760px)').matches;
  var hasIO='IntersectionObserver' in window;
  if(!reduce) root.classList.add('js');
  function get(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
  function put(k,v){ try{ if(v) localStorage.setItem(k,v); else localStorage.removeItem(k); }catch(e){} }

  // ---- the three masses arrive one after the other, each coming to rest on the next; then nothing moves
  var DUR=small?2000:2600;
  function ease(q){ return 1-Math.pow(1-q,4); }
  function setRv(svg,t){
    [].forEach.call(svg.querySelectorAll('[data-an]'),function(el){
      var tt=el.getAttribute('data-t').split(' '), a=+tt[0], b=+tt[1];
      var q=ease(Math.min(1,Math.max(0,(t-a)/(b-a)))), v=el.getAttribute('data-v').split(' ');
      el.setAttribute('opacity',Math.min(1,q*1.6).toFixed(3));
      el.setAttribute('transform','translate('+(v[0]*(1-q)).toFixed(1)+' '+(v[1]*(1-q)).toFixed(1)+')');
    });
  }
  var hero=d.querySelector('.hero'), rv=d.querySelector('[data-rv]');
  if(!reduce && rv){
    setRv(rv,0);
    var t0=null;
    (function f(now){ if(now===undefined){ requestAnimationFrame(f); return; }
      if(t0===null) t0=now+450; var t=Math.max(0,(now-t0)/DUR); setRv(rv,Math.min(1,t)); if(t<1) requestAnimationFrame(f); })();
    requestAnimationFrame(function(){ requestAnimationFrame(function(){ hero.classList.add('go'); }); });
  }

  // ---- text and figures arrive softly, once
  var targets=[].slice.call(d.querySelectorAll('[data-r]'));
  function showAll(){ targets.forEach(function(t){ t.classList.add('in'); }); }
  if(reduce || !hasIO){ showAll(); }
  else{
    var io=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } }); },
      {threshold:.06, rootMargin:'0px 0px -6% 0px'});
    targets.forEach(function(t){ io.observe(t); });
    addEventListener('beforeprint', showAll);
  }

  // ---- palette: one switch recolours the whole page
  var pcs=[].slice.call(d.querySelectorAll('.pc[data-pal]')), meta=d.querySelector('meta[name=theme-color]');
  function setPal(k){
    if(k==='a') root.removeAttribute('data-pal'); else root.setAttribute('data-pal',k);
    pcs.forEach(function(c){ var on=c.getAttribute('data-pal')===k; c.classList.toggle('on',on);
      var b=c.querySelector('.pc-b'); b.setAttribute('aria-pressed',on?'true':'false'); b.textContent=on?'✓ مطبّقة':'طبّق على الصفحة كلها'; });
    if(meta) meta.setAttribute('content',getComputedStyle(root).getPropertyValue('--c1').trim());
    put('alraya9-pal',k==='a'?'':k);
  }
  pcs.forEach(function(c){ c.querySelector('.pc-b').addEventListener('click',function(){ setPal(c.getAttribute('data-pal')); }); });
  setPal(get('alraya9-pal')||'a');

  // ---- top bar: current section; it steps aside while reading down
  var secs=[].slice.call(d.querySelectorAll('main [data-nav]'));
  var tb=d.querySelector('.tb'), tbm=d.querySelector('.tb-m'), links=[].slice.call(d.querySelectorAll('.tb-l a'));
  var last=-1, lastY=scrollY, ticking=false;
  function tick(){
    ticking=false;
    var vh=innerHeight, mid=vh*.4, cur=-1;
    for(var i=0;i<secs.length;i++){ if(secs[i].getBoundingClientRect().top<mid) cur=i; }
    if(cur!==last){ last=cur; var id=cur>=0?secs[cur].id:'';
      links.forEach(function(a){ var on=a.getAttribute('href')==='#'+id; a.classList.toggle('cur',on); if(on) a.setAttribute('aria-current','true'); else a.removeAttribute('aria-current'); }); }
    var sy=scrollY;
    if(!tb.classList.contains('open')){
      if(sy<vh*.7) tb.classList.remove('show');
      else if(sy<lastY-6) tb.classList.add('show');
      else if(sy>lastY+6) tb.classList.remove('show');
    }
    lastY=sy;
  }
  addEventListener('scroll',function(){ if(!ticking){ ticking=true; requestAnimationFrame(tick); } },{passive:true});
  addEventListener('resize',tick); tick();
  function closeM(){ tb.classList.remove('open'); tbm.setAttribute('aria-expanded','false'); }
  tbm.addEventListener('click',function(e){ e.stopPropagation(); var o=tb.classList.toggle('open'); tbm.setAttribute('aria-expanded',o?'true':'false'); });
  [].forEach.call(d.querySelectorAll('.tb-l a, .tb-b'),function(a){ a.addEventListener('click',function(){ closeM(); tb.classList.remove('show'); }); });
  d.addEventListener('click',function(e){ if(!tb.contains(e.target)) closeM(); });
  addEventListener('keydown',function(e){ if(e.key==='Escape') closeM(); });
})();
