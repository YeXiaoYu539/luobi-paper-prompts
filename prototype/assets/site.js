(function(){
  /* 深浅色切换、领域菜单 */
  document.addEventListener('click',function(e){
    var t=e.target.closest('#theme');
    if(t){var r=document.documentElement,dark=r.getAttribute('data-theme')?r.getAttribute('data-theme')==='dark':matchMedia('(prefers-color-scheme:dark)').matches;
      r.setAttribute('data-theme',dark?'light':'dark');try{localStorage.setItem('luobi-theme',dark?'light':'dark')}catch(_){}}
    var m=document.querySelector('.field[open]');if(m&&!e.target.closest('.field'))m.removeAttribute('open');
  });
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){var m=document.querySelector('.field[open]');if(m)m.removeAttribute('open');}});
  /* 部署在 GitHub Pages 时，由网址推出仓库地址，显示在页脚 */
  var h=location.hostname;
  if(/\.github\.io$/.test(h)){var u=h.split('.')[0],r=location.pathname.split('/')[1];
    var a=document.getElementById('gh-link');if(a&&r){a.href='https://github.com/'+u+'/'+r;a.parentNode.hidden=false;}}
  /* 浏览量：不蒜子常要几秒才返回，先显示占位，取到数字后由它填入；本地打开或 20 秒仍无数字就隐藏 */
  ['site','page'].forEach(function(k){var c=document.getElementById('busuanzi_container_'+k+'_pv');if(!c)return;
    if(location.protocol==='file:')return;
    c.style.display='inline';
    setTimeout(function(){var v=document.getElementById('busuanzi_value_'+k+'_pv');if(v&&!/\d/.test(v.textContent))c.style.display='none';},20000);});
})();
