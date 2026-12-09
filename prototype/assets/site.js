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
})();
