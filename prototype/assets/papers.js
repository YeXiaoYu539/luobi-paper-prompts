(function(){
  var $=function(id){return document.getElementById(id)};
  var R=JSON.parse($('rules').textContent), list=$('plist'), items=[].slice.call(list.children);
  var st={d:'全部',v:'全部',rule:null,sort:'cites'};
  function apply(){
    var yes=st.rule?R[st.rule].yes:null, n=0;
    items.forEach(function(li){
      var ok=(st.d==='全部'||li.dataset.dir===st.d)&&(st.v==='全部'||li.dataset.vt===st.v||(st.v==='公开评审'&&li.dataset.rv==='1'))&&(!yes||yes.indexOf(li.id)>=0);
      li.classList.toggle('hide',!ok);if(ok)n++;
    });
    $('pcount').textContent=n;
    var rb=$('rulebar');
    if(st.rule){var r=R[st.rule];rb.classList.add('on');$('rb-t').innerHTML='写作规则 <b>'+r.label+'</b>：'+r.page+'页统计，'+r.n+' 篇里 '+r.yes.length+' 篇做到，下面是这 '+r.yes.length+' 篇。';}
    else rb.classList.remove('on');
  }
  function sort(){
    items.sort(function(a,b){return st.sort==='year'?(b.dataset.year-a.dataset.year)||(b.dataset.cites-a.dataset.cites):(b.dataset.cites-a.dataset.cites)});
    items.forEach(function(li){list.appendChild(li)});
  }
  document.addEventListener('click',function(e){
    var b=e.target.closest('button');if(!b)return;
    var g=b.parentNode;
    if(b.dataset.d){st.d=b.dataset.d;}
    else if(b.dataset.v){st.v=b.dataset.v;}
    else if(b.dataset.s){st.sort=b.dataset.s;sort();}
    else if(b.id==='rb-x'){st.rule=null;history.replaceState(null,'',location.pathname);}
    else return;
    if(g.getAttribute('role')==='group')[].forEach.call(g.children,function(x){x.setAttribute('aria-pressed',String(x===b))});
    apply();
  });
  function fromHash(){
    var h=decodeURIComponent(location.hash.slice(1));
    if(/^rule=/.test(h)&&R[h.slice(5)]){st.rule=h.slice(5);apply();$('rulebar').scrollIntoView({block:'center'});}
    else if(h&&items.includes($(h))){var li=$(h);li.classList.remove('hide');var d=li.querySelector('details');if(d)d.open=true;
      li.scrollIntoView({block:'start'});li.classList.remove('hl');void li.offsetWidth;li.classList.add('hl');}
  }
  sort();apply();fromHash();addEventListener('hashchange',fromHash);
})();
