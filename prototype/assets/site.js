(function(){
  const theme = document.getElementById('theme');
  const root = document.documentElement;
  const media = matchMedia('(prefers-color-scheme: dark)');
  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : media.matches;
  function updateLabel(){
    theme.title = isDark() ? '切换至浅色模式' : '切换至深色模式';
    theme.setAttribute('aria-label',theme.title);
  }
  updateLabel();
  media.addEventListener?.('change',updateLabel);
  theme.addEventListener('click',()=>{
    root.dataset.theme = isDark() ? 'light' : 'dark';
    try { localStorage.setItem('luobi-theme',root.dataset.theme); } catch (_) {}
    updateLabel();
  });
  const menu = document.querySelector('.field');
  for(const type of ['click','focusin']){
    document.addEventListener(type,event=>{
      if(menu.open && !menu.contains(event.target)) menu.open = false;
    });
  }
  document.addEventListener('keydown',event=>{
    if(event.key === 'Escape' && menu.open){
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });
  // 统计结果到达后再显示，避免空白数字占位或网络失败时残留省略号。
  for (const scope of ['site','page']) {
    const box = document.getElementById('busuanzi_container_'+scope+'_pv');
    if (!box) continue;
    const value = document.getElementById('busuanzi_value_'+scope+'_pv');
    const reveal = () => {
      if (/\d/.test(value.textContent)) {
        box.style.display = 'inline';
        observer.disconnect();
      }
    };
    const observer = new MutationObserver(reveal);
    observer.observe(value, {childList:true, characterData:true, subtree:true});
    reveal();
  }
})();
