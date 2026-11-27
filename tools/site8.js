(function(){
  var d=document, root=d.documentElement;
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var small=matchMedia('(max-width: 640px)').matches;
  var hasIO='IntersectionObserver' in window;
  if(!reduce) root.classList.add('js');
  function get(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
  function put(k,v){ try{ if(v) localStorage.setItem(k,v); else localStorage.removeItem(k); }catch(e){} }

  // ---- opening: lines are set out, then the title arrives
  var op=d.querySelector('.op');
  if(op && !reduce) requestAnimationFrame(function(){ requestAnimationFrame(function(){ op.classList.add('go'); }); });

  // ---- text and figures arrive softly, once
  var targets=[].slice.call(d.querySelectorAll('[data-r]'));
  function showAll(){ targets.forEach(function(t){ t.classList.add('in'); }); }
  if(reduce || !hasIO){ showAll(); }
  else{
    var io=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } }); },
      {threshold:.08, rootMargin:'0px 0px -6% 0px'});
    targets.forEach(function(t){ io.observe(t); });
    addEventListener('beforeprint', showAll);
  }

  // ---- each mark is assembled once, in the order of its idea
  var DUR=small?1500:2300;
  function ease(q){ return q<.5 ? 4*q*q*q : 1-Math.pow(-2*q+2,3)/2; }
  function setRv(svg,t){
    [].forEach.call(svg.querySelectorAll('[data-an]'),function(el){
      var tt=el.getAttribute('data-t').split(' '), a=+tt[0], b=+tt[1];
      var q=ease(Math.min(1,Math.max(0,(t-a)/(b-a)))), an=el.getAttribute('data-an');
      if(an==='slide'){
        var v=el.getAttribute('data-v').split(' ');
        el.setAttribute('opacity',Math.min(1,q*2).toFixed(3));
        el.setAttribute('transform','translate('+(v[0]*(1-q)).toFixed(1)+' '+(v[1]*(1-q)).toFixed(1)+')');
      }
      else if(an==='set'){
        var c=el.getAttribute('data-c').split(' '), k=+el.getAttribute('data-v');
        el.setAttribute('opacity',Math.min(1,q*1.8).toFixed(3));
        el.setAttribute('transform','translate('+c[0]+' '+c[1]+') scale('+(1+(k-1)*(1-q)).toFixed(3)+') translate('+(-c[0])+' '+(-c[1])+')');
      }
      else if(an==='wipe'){
        var bx=el.getAttribute('data-box').split(' ').map(Number), m=el.getAttribute('data-m');
        if(m==='up'){ el.setAttribute('y',bx[1]+bx[3]*(1-q)); el.setAttribute('height',bx[3]*q); }
        else { el.setAttribute('width',bx[2]*q); }
      }
      else if(an==='draw'){ el.setAttribute('stroke-dashoffset',(1.02*(1-q)).toFixed(4)); }
    });
  }
  function play(svg){
    var t0=null;
    function f(now){ if(t0===null) t0=now+250; var t=Math.max(0,(now-t0)/DUR); setRv(svg,Math.min(1,t)); if(t<1) requestAnimationFrame(f); }
    requestAnimationFrame(f);
  }
  var rvs=[].slice.call(d.querySelectorAll('[data-rv]'));
  if(!reduce && hasIO){
    rvs.forEach(function(s){ setRv(s,0); });
    var ro=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ ro.unobserve(e.target); play(e.target); } }); },{threshold:.5});
    rvs.forEach(function(s){ ro.observe(s); });
  }

  // ---- palette: one switch recolours every logo and application on the page
  var pcs=[].slice.call(d.querySelectorAll('.pc[data-pal]')), meta=d.querySelector('meta[name=theme-color]');
  function setPal(k){
    if(k==='a') root.removeAttribute('data-pal'); else root.setAttribute('data-pal',k);
    pcs.forEach(function(c){ var on=c.getAttribute('data-pal')===k; c.classList.toggle('on',on);
      var b=c.querySelector('.pc-b'); b.setAttribute('aria-pressed',on?'true':'false'); b.textContent=on?'✓ مطبّقة':'طبّق على العرض كله'; });
    if(meta) meta.setAttribute('content',getComputedStyle(root).getPropertyValue('--c1').trim());
    put('alraya8-pal',k==='a'?'':k);
  }
  pcs.forEach(function(c){ c.querySelector('.pc-b').addEventListener('click',function(){ setPal(c.getAttribute('data-pal')); }); });
  setPal(get('alraya8-pal')||'a');

  // ---- social media: the same grid with another direction's mark
  var feed=d.getElementById('feed'), chips=[].slice.call(d.querySelectorAll('.chip'));
  chips.forEach(function(c){ c.addEventListener('click',function(){
    var k=c.getAttribute('data-k');
    chips.forEach(function(o){ o.classList.toggle('on',o===c); o.setAttribute('aria-pressed',o===c?'true':'false'); });
    feed.classList.add('swap');
    setTimeout(function(){
      [].forEach.call(feed.querySelectorAll('use.sw'),function(u){
        var id='L-'+k+'-'+u.getAttribute('data-kind'), s=d.getElementById(id), vb=s.getAttribute('viewBox').split(' ');
        u.setAttribute('href','#'+id); u.setAttribute('width',vb[2]); u.setAttribute('height',vb[3]);
        u.ownerSVGElement.setAttribute('viewBox',s.getAttribute('viewBox'));
      });
      feed.classList.remove('swap');
    }, reduce?0:220);
  }); });

  // ---- choosing a direction
  var cards=[].slice.call(d.querySelectorAll('[data-pick]')), pick=d.querySelector('.pick');
  function choose(n){
    var name='';
    cards.forEach(function(c){ var on=c.getAttribute('data-pick')===n; c.classList.toggle('on',on);
      var b=c.querySelector('.cc-b'); b.setAttribute('aria-pressed',on?'true':'false'); b.textContent=on?'✓ اختياري':'أفضّل هذا الاتجاه';
      if(on) name=n+' · '+c.getAttribute('data-name'); });
    if(pick){ pick.hidden=!name; if(name) pick.querySelector('.pick-n').textContent=name; }
    put('alraya8-pick',name?n:'');
  }
  cards.forEach(function(c){ c.querySelector('.cc-b').addEventListener('click',function(){ choose(c.classList.contains('on')?'':c.getAttribute('data-pick')); }); });
  if(pick){
    pick.querySelector('.pick-x').addEventListener('click',function(){ choose(''); });
    var cb=pick.querySelector('.pick-c');
    cb.addEventListener('click',function(){
      var on=d.querySelector('.pc.on h3');
      var txt='الاتجاه المفضّل لهوية الراية: '+pick.querySelector('.pick-n').textContent+(on?' — الألوان: '+on.textContent:'');
      function done(){ cb.textContent='تم النسخ'; setTimeout(function(){ cb.textContent='نسخ الاختيار'; },1800); }
      if(navigator.clipboard && navigator.clipboard.writeText){ navigator.clipboard.writeText(txt).then(done,function(){}); }
    });
  }
  var saved=get('alraya8-pick'); if(saved) choose(saved);

  // ---- navigation: current section, dots colour, top bar that steps aside while reading
  var secs=[].slice.call(d.querySelectorAll('[data-nav]'));
  var dots=[].slice.call(d.querySelectorAll('.dots a')), dnav=d.querySelector('.dots');
  var tb=d.querySelector('.tb'), tbc=d.querySelector('.tb-c'), tbm=d.querySelector('.tb-m');
  var darks=[].slice.call(d.querySelectorAll('.op,.intro,.close,.end'));
  var ids=dots.map(function(a){ return a.getAttribute('href').slice(1); });
  var last=-1, lastY=scrollY, ticking=false;
  function tick(){
    ticking=false;
    var vh=innerHeight, mid=vh*.4, cur=0;
    for(var i=0;i<secs.length;i++){ if(secs[i].getBoundingClientRect().top<mid) cur=i; }
    if(cur!==last){ last=cur;
      var k=-1; for(var j=cur;j>=0&&k<0;j--) k=ids.lastIndexOf(secs[j].id);
      dots.forEach(function(a,i){ a.classList.toggle('cur',i===k); if(i===k) a.setAttribute('aria-current','true'); else a.removeAttribute('aria-current'); });
      tbc.textContent=secs[cur].getAttribute('data-nav');
    }
    var y=vh/2; dnav.classList.toggle('dark',darks.some(function(el){ var r=el.getBoundingClientRect(); return r.top<y && r.bottom>y; }));
    var sy=scrollY;
    if(!tb.classList.contains('open')){
      if(sy<vh*.6) tb.classList.remove('show');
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
