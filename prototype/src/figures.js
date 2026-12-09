(function(){
  var $=function(id){return document.getElementById(id)};
  var D=JSON.parse($('data').textContent), CATS=['示意图','数据图','组合图'];
  var cur=-1, filt='全部', dirf='全部', DIRS={A:'定位与状态估计',B:'运动控制与操作',C:'计算机视觉'}, stamp=$('stamp'), hint=$('hint'), HINT=hint.textContent;
  function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')}
  function pad(n){return (n<10?'0':'')+n}
  function cite(s){return s['第一作者']+'，'+s['标题']+'，'+s['发表处']+'，'+s['年份']}

  /* 筛选 */
  function dirOf(f){return DIRS[f.id.charAt(0)]}
  function shown(f){return (filt==='全部'||f['大类']===filt)&&(dirf==='全部'||dirOf(f)===dirf)}
  var seg2=$('seg2'), dtabs=['全部'].concat(['A','B','C'].map(function(k){return DIRS[k]}).filter(function(d){return D.some(function(f){return dirOf(f)===d})}));
  seg2.innerHTML=dtabs.map(function(c){var n=c==='全部'?D.length:D.filter(function(f){return dirOf(f)===c}).length;
    return '<button data-d="'+c+'" aria-pressed="'+(c===dirf)+'">'+c+'<sup>'+n+'</sup></button>'}).join('');
  var seg=$('seg'), tabs=['全部'].concat(CATS.filter(function(c){return D.some(function(f){return f['大类']===c})}));
  seg.innerHTML=tabs.map(function(c){var n=c==='全部'?D.length:D.filter(function(f){return f['大类']===c}).length;
    return '<button data-f="'+c+'" aria-pressed="'+(c===filt)+'">'+c+'<sup>'+n+'</sup></button>'}).join('');

  /* 图片墙 */
  var tiles=D.map(function(f,i){
    return '<button class="tile" data-i="'+i+'" data-cat="'+f['大类']+'" aria-label="'+esc(f['名称'])+'">'+
      '<span class="plate"><img src="'+f.src+'" alt="'+esc(f['名称'])+'" loading="lazy" width="'+f.w+'" height="'+f.h+'"></span>'+
      '<span class="cap"><span class="no">'+pad(i+1)+'</span><span class="nm s6">'+esc(f['名称'])+'</span>'+
      '<span class="dots" aria-hidden="true">'+f['配色'].slice(0,5).map(function(c){return '<i style="background:'+c.hex+'"></i>'}).join('')+'</span>'+
      '<span class="src">'+esc(f['出处']['发表处'])+' · '+f['出处']['年份']+'</span></span></button>';
  });
  var gal=$('gallery'), holder=document.createElement('div');
  holder.innerHTML=tiles.join(''); var nodes=[].slice.call(holder.children), ncol=0;
  function layout(force){                       /* 按顺序把每张图放进当前最矮的一列 */
    var n=innerWidth>=1000?3:innerWidth>=640?2:1; if(n===ncol&&!force)return; ncol=n;
    gal.innerHTML=''; var cols=[],hs=[];
    for(var k=0;k<n;k++){var c=document.createElement('div');c.className='gcol';gal.appendChild(c);cols.push(c);hs.push(0);}
    nodes.forEach(function(t){
      var f=D[+t.dataset.i]; if(!shown(f))return;
      var k=hs.indexOf(Math.min.apply(null,hs)); cols[k].appendChild(t); hs[k]+=f.h/f.w+0.22;
    });
  }
  function empty(){$('gempty').hidden=D.some(shown);}
  layout(); addEventListener('resize',function(){layout()});

  /* 提示词排版（与引言页同一套稿纸样式） */
  function paper(t){
    return t.split('\n').map(function(l){
      var c='ln';
      if(/^(风格要点|配色方案|要求)/.test(l))c+=' h';
      else if(/^\d+\.\s/.test(l)||/^-\s/.test(l))c+=' i1';
      var h=esc(l).replace(/【[^】]*】/g,function(m){return '<span class="slot">'+m+'</span>'});
      return '<div class="'+c+'">'+(h||'&nbsp;')+'</div>';
    }).join('');
  }

  /* 查看器 */
  var viewer=$('viewer'), lastFocus=null;
  function visible(){return D.map(function(_,i){return i}).filter(function(i){return shown(D[i])})}
  function open(i,push){
    var f=D[i]; cur=i; var s=f['出处'];
    $('v-idx').textContent=pad(i+1)+' / '+pad(D.length);
    $('v-img').src=f.src; $('v-img').alt=f['名称'];
    $('v-src').innerHTML='出处：'+esc(cite(s))+'。<a href="https://doi.org/'+esc(s.DOI)+'" target="_blank" rel="noopener">原文</a> · '+esc(s['协议'])+'，从原文裁切';
    $('v-cat').textContent=f['大类']+(f['大类']==='数据图'?' · 交付图片':' · 交付 PPT');
    $('v-name').textContent=f['名称'];
    $('v-pal').innerHTML=f['配色'].map(function(c){return '<li><button data-hex="'+c.hex+'" title="复制 '+c.hex+'"><i style="background:'+c.hex+'"></i><span>'+c.hex+'<small>'+esc(c['用途'])+'</small></span></button></li>'}).join('');
    $('v-style').innerHTML=f['风格要点'].map(function(t){return '<li>'+esc(t)+'</li>'}).join('');
    $('v-prompt').innerHTML=paper(f['提示词']);
    hint.textContent=HINT;
    if(viewer.hidden){lastFocus=document.activeElement;viewer.hidden=false;document.body.classList.add('lock');}
    viewer.querySelector('.vbox').scrollTop=0;
    viewer.querySelector('.vbox').focus({preventScroll:true});
    if(push!==false)history.replaceState(null,'','#'+f.id);
  }
  function close(){viewer.hidden=true;document.body.classList.remove('lock');history.replaceState(null,'',location.pathname+location.search);if(lastFocus)lastFocus.focus();}
  function step(d){var v=visible(),k=v.indexOf(cur);if(k<0)k=0;open(v[(k+d+v.length)%v.length]);}

  /* 复制 */
  function ok(msg){stamp.classList.remove('on');void stamp.offsetWidth;stamp.classList.add('on');hint.textContent=msg;}
  function text(t,msg){
    if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(function(){ok(msg)},function(){fallback(t,msg)});
    else fallback(t,msg);
  }
  function fallback(t,msg){
    var a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.appendChild(a);a.select();
    var r=false;try{r=document.execCommand('copy')}catch(_){}document.body.removeChild(a);
    if(r)ok(msg);else hint.textContent='浏览器不允许自动复制，请展开下方“提示词全文”手动选择复制。';
  }
  function pngBlob(f){
    return new Promise(function(res,rej){
      var im=new Image();im.onload=function(){
        var pad=24,c=document.createElement('canvas');c.width=im.naturalWidth+pad*2;c.height=im.naturalHeight+pad*2;
        var g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.drawImage(im,pad,pad);
        c.toBlob(function(b){b?res(b):rej()},'image/png');
      };im.onerror=rej;im.src=f.src;
    });
  }
  function copyImg(){
    var f=D[cur];
    if(window.ClipboardItem&&navigator.clipboard&&navigator.clipboard.write){
      navigator.clipboard.write([new ClipboardItem({'image/png':pngBlob(f)})]).then(function(){ok('图片已复制，粘贴到智能体的对话框。')},function(){save(f)});
    }else save(f);
  }
  function save(f){
    pngBlob(f).then(function(b){var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='落笔-'+f.id+'.png';document.body.appendChild(a);a.click();a.remove();
      hint.textContent='这个浏览器不支持复制图片，已改为下载，把下载的图片拖进对话框即可。';});
  }
  function palText(f){
    return '配色方案（参考：'+f['名称']+'）\n'+f['配色'].map(function(c){return c.hex+'  '+c['用途']}).join('\n');
  }

  document.addEventListener('click',function(e){
    var t=e.target.closest('button,[data-close]');if(!t)return;
    if(t.hasAttribute('data-close')){close();return;}
    if(t.dataset.f){filt=t.dataset.f;[].forEach.call(seg.children,function(b){b.setAttribute('aria-pressed',String(b===t))});
      layout(true);empty();}
    else if(t.dataset.d){dirf=t.dataset.d;[].forEach.call(seg2.children,function(b){b.setAttribute('aria-pressed',String(b===t))});layout(true);empty();}
    else if(t.dataset.i)open(+t.dataset.i);
    else if(t.dataset.step)step(+t.dataset.step);
    else if(t.dataset.copy==='img')copyImg();
    else if(t.dataset.copy==='prompt')text(D[cur]['提示词'],'提示词已复制。粘贴后把红色【】处换成你的内容。');
    else if(t.dataset.copy==='pal')text(palText(D[cur]),'配色已复制。');
    else if(t.dataset.hex)text(t.dataset.hex,t.dataset.hex+' 已复制。');
  });
  document.addEventListener('keydown',function(e){
    if(viewer.hidden)return;
    if(e.key==='Escape')close();
    else if(e.key==='ArrowRight')step(1);
    else if(e.key==='ArrowLeft')step(-1);
  });
  var h=decodeURIComponent(location.hash.slice(1));
  if(/^cat=/.test(h)){var b=seg.querySelector('[data-f="'+h.slice(4)+'"]');if(b)b.click();}
  else if(h){D.forEach(function(f,i){if(f.id===h)open(i,false)})}
})();
