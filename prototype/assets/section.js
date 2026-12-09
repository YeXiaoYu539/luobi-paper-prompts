(function(){
  var $=function(id){return document.getElementById(id)};
  var raw={full:$('p-full').textContent.replace(/^\n+|\s+$/g,''),short:$('p-short').textContent.replace(/^\n+|\s+$/g,'')};
  var st={mode:'full',venue:null,ref:false};
  var paper=$('paper'),more=$('more'),hint=$('hint'),stamp=$('stamp');
  var HINT=hint.textContent;
  var V_FULL=/【期刊或会议的名称[^】]*】/, V_SHORT=/投稿去向：【名称】/, REF=/参考论文：【[^】]*】\n/;
  var FILL='\u0001',END='\u0002';

  function build(mark){
    var t=raw[st.mode];
    var v=st.venue?(mark?FILL+st.venue+END:st.venue):null;
    if(st.mode==='full'){
      if(v)t=t.replace(V_FULL,v);
      t=t.replace(REF,st.ref?'参考论文：【'+document.body.getAttribute('data-ref')+'】\n':'');
    }else if(v){t=t.replace(V_SHORT,'投稿去向：'+v);}
    return t;
  }
  function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}
  function render(){
    var lines=build(true).split('\n'),html='';
    for(var i=0;i<lines.length;i++){
      var l=lines[i],c='ln';
      if(/^第.步：/.test(l))c+=' h';
      else if(/^(结构|表达|底线|我的材料)$/.test(l))c+=' sub';
      else if(/^\s+-\s/.test(l))c+=' i2';
      else if(/^\d+\.\s/.test(l))c+=' i1';
      var h=esc(l).replace(/【[^】]*】/g,function(m){return /^【(待补|引用)/.test(m)?m:'<span class="slot">'+m+'</span>'})
        .replace(new RegExp(FILL+'([^'+END+']*)'+END,'g'),'<span class="filled">$1</span>');
      html+='<div class="'+c+'">'+(h||'&nbsp;')+'</div>';
    }
    paper.innerHTML=html;
    var isShort=st.mode==='short';
    if(isShort){paper.setAttribute('data-collapsed','false');more.style.display='none';}
    else{more.style.display='';paper.setAttribute('data-collapsed',String(!st.open));$('toggle').textContent=st.open?'收起':'展开全文';more.classList.toggle('open',!!st.open);}
    $('ref-wrap').style.display=isShort?'none':'';
  }
  function press(group,attr,val){
    [].forEach.call(document.querySelectorAll('['+attr+']'),function(b){b.setAttribute('aria-pressed',String(b.getAttribute(attr)===val))});
  }
  document.addEventListener('click',function(e){
    var li=e.target.closest('.meters li.has');
    if(li&&!e.target.closest('a')){li.classList.toggle('open');li.setAttribute('aria-expanded',li.classList.contains('open'));return;}
    var b=e.target.closest('button');if(!b)return;
    if(b.dataset.mode){st.mode=b.dataset.mode;press(0,'data-mode',st.mode);render();}
    else if(b.dataset.venue){st.venue=st.venue===b.dataset.venue?null:b.dataset.venue;press(0,'data-venue',st.venue);render();}
    else if(b.id==='toggle'){st.open=!st.open;render();if(!st.open)paper.scrollIntoView({block:'start'});}
    else if(b.id==='ev-more'){var m=$('meters');m.classList.toggle('all');b.textContent=m.classList.contains('all')?'收起':b.getAttribute('data-label');}
    else if(b.id==='copy'||b.id==='dock-copy'){copy();}
  });
  $('ref').addEventListener('change',function(){st.ref=this.checked;render();});

  function done(ok){
    if(ok){stamp.classList.remove('on');void stamp.offsetWidth;stamp.classList.add('on');hint.textContent='已复制。粘贴到你的智能体，把红色虚线处换成你的材料。';}
    else{
      st.open=true;render();
      var r=document.createRange();r.selectNodeContents(paper);var s=getSelection();s.removeAllRanges();s.addRange(r);
      hint.textContent='这个浏览器不允许自动复制。全文已选中，请长按或按 Ctrl+C 复制。';
    }
    clearTimeout(done.t);done.t=setTimeout(function(){hint.textContent=HINT},6000);
  }
  function legacy(text){
    var ta=document.createElement('textarea');ta.value=text;ta.setAttribute('readonly','');
    ta.style.cssText='position:fixed;top:0;left:0;opacity:0';document.body.appendChild(ta);ta.select();ta.setSelectionRange(0,text.length);
    var ok=false;try{ok=document.execCommand('copy')}catch(_){}
    document.body.removeChild(ta);return ok;
  }
  function copy(){
    var text=build(false);
    if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(text).then(function(){done(true)},function(){done(legacy(text))});}
    else done(legacy(text));
  }

  var q=location.hash;                      /* 仅用于截图预览：#dark #open #short #venue */
  if(/dark/.test(q))document.documentElement.setAttribute('data-theme','dark');
  if(/who/.test(q)){var w=document.querySelector('.meters li.has');if(w)w.classList.add('open');}
  if(/open/.test(q))st.open=true;
  if(/short/.test(q)){st.mode='short';press(0,'data-mode','short');}
  if(/venue/.test(q)){st.venue='领域期刊';press(0,'data-venue','领域期刊');}
  if(/all/.test(q)&&$('meters'))$('meters').classList.add('all');
  render();
  /* 手机：提示词卡片不在视野里时，底部显示复制条 */
  var dock=$('dock'),card=document.getElementById('prompt');
  if(dock&&card&&window.IntersectionObserver){
    new IntersectionObserver(function(es){var v=es[0].isIntersecting||es[0].boundingClientRect.top>0;dock.classList.toggle('on',!v);}).observe(card);
  }
  /* 电脑：左栏本页目录随滚动高亮 */
  var toc=[].slice.call(document.querySelectorAll('.toc a'));
  if(toc.length){
    var secs=toc.map(function(a){return document.getElementById(a.getAttribute('href').slice(1))}).filter(Boolean),tk=0;
    function spy(){tk=0;var cur=secs[0];secs.forEach(function(s){if(s.getBoundingClientRect().top<innerHeight*0.3)cur=s;});
      toc.forEach(function(a){a.classList.toggle('on',a.getAttribute('href')==='#'+cur.id)});}
    addEventListener('scroll',function(){if(!tk)tk=requestAnimationFrame(spy);},{passive:true});spy();
  }
})();
