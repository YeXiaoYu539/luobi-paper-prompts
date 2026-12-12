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
  // 只统计正式站点的一次页面加载。切换范例、图样、配色不会重复计数。
  const box = document.getElementById('traffic');
  if (box?.dataset.provider !== 'busuanzi' || location.protocol !== 'https:' || location.hostname !== 'yexiaoyu539.github.io' ||
      !location.pathname.startsWith('/luobi-paper-prompts/') || window.top !== window.self) return;

  const address = location.origin + location.pathname.replace(/\/index\.html$/, '/');
  const key = 'luobi:views:v1:' + address;
  const stats = box.querySelector('.view-numbers');
  const note = box.querySelector('.view-status');
  const valid = entry => entry && Number.isSafeInteger(entry.site) && Number.isSafeInteger(entry.page) &&
    entry.site >= entry.page && entry.page >= 1 && Number.isFinite(entry.time) && entry.time > 0;
  function show(entry, cached) {
    stats.hidden = false;
    box.querySelector('.site-views').textContent = entry.site.toLocaleString('zh-CN');
    box.querySelector('.page-views').textContent = entry.page.toLocaleString('zh-CN');
    note.textContent = cached ? '上次更新 ' + new Date(entry.time).toLocaleString('zh-CN', {
      month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'
    }) : '2026.12.13 起';
  }
  async function countViews(){
    box.hidden = false;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 6000);
    try {
      // 只向计数接口提交公开的规范地址，无查询串、页内锚点、标识符及 Cookie。
      const response = await fetch('https://bsz.iirose.cn/api', {
        method:'POST', headers:{'x-bsz-referer':address}, referrerPolicy:'no-referrer',
        credentials:'omit', redirect:'error', signal:controller.signal
      });
      if (!response.ok) throw Error('PV');
      const result = await response.json();
      const entry = {site:result.data?.site_pv, page:result.data?.page_pv, time:Date.now()};
      if (result.success !== true || !valid(entry)) throw Error('PV');
      show(entry, false);
      try { localStorage.setItem(key, JSON.stringify(entry)); } catch (_) {}
    } catch (_) {
      // 请求超时无法判定服务端是否已计数，避免重试造成一次访问记两次。
      let cached;
      try { cached = JSON.parse(localStorage.getItem(key)); } catch (_) {}
      if (valid(cached)) show(cached, true);
      else note.textContent = '浏览统计暂不可用';
    } finally {
      clearTimeout(timeout);
      box.removeAttribute('aria-busy');
    }
  }
  if (document.prerendering) document.addEventListener('prerenderingchange',countViews,{once:true});
  else countViews();
})();
