(function () {
  const $ = id => document.getElementById(id);
  const cards = [...document.querySelectorAll('.sample')];
  const direction = $('direction');
  const kind = $('kind');
  const reading = $('reading');
  const prompt = $('prompt');
  const paper = $('paper');
  const hint = $('hint');
  const help = hint.textContent;
  const short = $('p-short').textContent.trim();
  const full = $('p-full').textContent.trim();
  const batch = 3;
  let style = '';
  let expanded = false;
  let selected = null;
  let fromComparison = false;
  let examining = null;
  let mode = 'short';
  let venue = '';
  let open = false;
  let statusTimer;

  function press(selector, active) {
    document.querySelectorAll(selector).forEach(button => {
      button.setAttribute('aria-pressed', String(button === active));
    });
  }

  function filter() {
    let count = 0;
    for (const card of cards) {
      const match = (!style || card.dataset.style === style)
        && (!direction.value || direction.value === card.dataset.dir)
        && (!kind.value || kind.value === card.dataset.kind);
      if (match) count++;
      card.hidden = !match || (!expanded && count > batch);
    }
    $('shown').textContent = count ? count + ' 个写作范例' : '没有符合条件的范例';
    $('browse-more').hidden = count <= batch;
    $('browse-more').textContent = expanded ? '收起范例 ↑' : '查看其余 ' + (count - batch) + ' 个范例 ↓';
    $('clear-filters').hidden = !style && !direction.value && !kind.value;
  }

  function applyFilters() {
    expanded = false;
    filter();
  }

  document.querySelector('.styles').addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button) return;
    style = button.dataset.style;
    press('.styles button', button);
    applyFilters();
  });
  direction.addEventListener('change', applyFilters);
  kind.addEventListener('change', applyFilters);
  $('clear-filters').addEventListener('click', () => {
    direction.value = kind.value = '';
    document.querySelector('.styles button').click();
  });
  $('browse-more').addEventListener('click', () => {
    expanded = !expanded;
    filter();
    if (!expanded) $('examples').scrollIntoView();
    else cards.filter(card => !card.hidden)[batch]?.querySelector('.analyze').focus({preventScroll:true});
  });

  function build() {
    const reference = $('ref').checked ? '参考论文：【' + document.body.dataset.ref + '】' : '';
    const idea = selected ? '写法参考（' + (fromComparison ? selected.dataset.style : selected.querySelector('.sample-source b').textContent) +
      '）：' + selected.dataset.hint + '请按我的研究灵活取舍。' : '';
    if (mode === 'full') {
      const detail = full.replace(/投稿去向：【[^】]*】/, venue ? '投稿去向：' + venue : '投稿去向：【如有目标期刊或会议，请填写】')
        .replace(/参考论文：【[^】]*】\n/, reference ? reference + '\n' : '');
      return [idea, detail].filter(Boolean).join('\n\n');
    }
    const base = short.replace(/投稿去向：【名称】。?/, '').replace(/(?:我的)?材料：【[^】]*】\s*$/, '').trim();
    return [base, idea, venue && '投稿去向：' + venue, reference, '我的材料：【粘贴或上传】'].filter(Boolean).join('\n');
  }

  function render() {
    clearTimeout(statusTimer);
    hint.textContent = help;
    $('stamp').classList.remove('on');
    $('choice').hidden = !selected;
    $('picked').textContent = selected ? (fromComparison ? selected.dataset.style + '开头' : selected.querySelector('h3').textContent) : '';
    for (const card of cards) {
      const chosen = selected === card;
      const button = card.querySelector('.adopt');
      button.setAttribute('aria-pressed', String(chosen));
      button.textContent = chosen ? '已选用 ✓' : '借鉴这种写法';
      card.classList.toggle('chosen', chosen);
    }
    paper.replaceChildren();
    for (const line of build().split('\n')) {
      const row = document.createElement('div');
      row.className = 'ln';
      if (/^第.步：/.test(line)) row.classList.add('h');
      if (/^(结构|表达|底线|我的材料)$/.test(line)) row.classList.add('sub');
      if (line.startsWith('写法参考')) row.classList.add('idea');
      for (const part of line.split(/(【[^】]*】)/)) {
        if (!part.startsWith('【')) row.append(part);
        else {
          const slot = document.createElement('span');
          slot.className = 'slot';
          slot.textContent = part;
          row.append(slot);
        }
      }
      paper.append(row);
    }
    paper.dataset.collapsed = String(mode === 'full' && !open);
    $('more').hidden = mode !== 'full';
    $('more').classList.toggle('open', open);
    $('toggle').textContent = open ? '收起' : '展开全文';
    $('toggle').setAttribute('aria-expanded', String(open));
    $('dock-copy').textContent = selected ? '复制所选写法' : '复制提示词';
  }

  function choose(card, comparisonChoice = false) {
    selected = card;
    fromComparison = comparisonChoice;
    render();
    prompt.focus({preventScroll:true});
    prompt.scrollIntoView({block:'start'});
  }

  for (const card of cards) {
    card.querySelector('.adopt').addEventListener('click', () => choose(card));
    card.querySelector('.analyze').addEventListener('click', () => {
      examining = card;
      $('reading-body').replaceChildren(card.querySelector('template').content.cloneNode(true));
      reading.showModal();
      reading.scrollTop = 0;
    });
  }
  for (const dialog of document.querySelectorAll('.writing dialog')) {
    dialog.querySelector('.dismiss').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', event => {
      if (event.target !== dialog) return;
      const rect = dialog.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right ||
          event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
    });
  }
  const comparison = $('compare');
  if (comparison) {
    document.querySelector('.compare-open').addEventListener('click', () => comparison.showModal());
    comparison.querySelectorAll('[data-example]').forEach(button => {
      button.addEventListener('click', () => {
        comparison.close();
        choose(cards.find(card => card.dataset.key === button.dataset.example), true);
      });
    });
  }
  $('reading-choose').addEventListener('click', () => {
    reading.close();
    choose(examining);
  });
  document.querySelector('.skip-examples').addEventListener('click', event => {
    event.preventDefault();
    mode = 'short';
    press('[data-mode]', document.querySelector('[data-mode="short"]'));
    choose(null);
  });
  $('change-example').addEventListener('click', () => {
    document.querySelector('.styles button').focus({preventScroll:true});
    $('examples').scrollIntoView();
  });
  $('remove-example').addEventListener('click', () => choose(null));
  $('ref').addEventListener('change', render);
  document.querySelectorAll('[data-mode]').forEach(button => button.addEventListener('click', () => {
    mode = button.dataset.mode;
    press('[data-mode]', button);
    render();
  }));
  document.querySelectorAll('[data-venue]').forEach(button => button.addEventListener('click', () => {
    venue = venue === button.dataset.venue ? '' : button.dataset.venue;
    press('[data-venue]', venue ? button : null);
    render();
  }));
  $('toggle').addEventListener('click', () => {
    open = !open;
    render();
    if (!open) prompt.scrollIntoView();
  });

  async function copy() {
    const text = build();
    let copied = false;
    try {
      await navigator.clipboard.writeText(text);
      copied = true;
    } catch {
      const input = document.createElement('textarea');
      input.value = text;
      input.style.cssText = 'position:fixed;opacity:0';
      document.body.append(input);
      input.select();
      try { copied = document.execCommand('copy'); } catch {}
      input.remove();
    }
    if (copied) {
      $('stamp').classList.remove('on');
      void $('stamp').offsetWidth;
      $('stamp').classList.add('on');
      hint.textContent = '提示词已复制。把它和你的材料一起发给智能体。';
      $('dock-copy').textContent = '已复制 ✓';
    } else {
      open = true;
      render();
      prompt.scrollIntoView();
      const range = document.createRange();
      range.selectNodeContents(paper);
      getSelection().removeAllRanges();
      getSelection().addRange(range);
      hint.textContent = '全文已选中，请长按或按 Ctrl+C 复制。';
    }
    clearTimeout(statusTimer);
    statusTimer = setTimeout(() => {
      hint.textContent = help;
      $('dock-copy').textContent = selected ? '复制所选写法' : '复制提示词';
    }, 4500);
  }
  $('copy').addEventListener('click', copy);
  $('dock-copy').addEventListener('click', copy);

  const meters = $('meters');
  function toggleMeter(item) {
    item.classList.toggle('open');
    item.setAttribute('aria-expanded', String(item.classList.contains('open')));
  }
  meters.addEventListener('click', event => {
    const item = event.target.closest('li.has');
    if (item && !event.target.closest('a')) toggleMeter(item);
  });
  meters.addEventListener('keydown', event => {
    if (event.target.matches('li.has') && ['Enter', ' '].includes(event.key)) {
      event.preventDefault();
      toggleMeter(event.target);
    }
  });
  $('ev-more')?.addEventListener('click', event => {
    const all = meters.classList.toggle('all');
    event.target.textContent = all ? '收起' : event.target.dataset.label;
  });
  if ('IntersectionObserver' in window) {
    const footer = document.querySelector('.foot');
    // 直接跳到自查或写作依据时可能跳过整张提示卡，观察从章首到卡片末尾的完整区域。
    const draft = $('draft');
    let pastPrompt = false, atFooter = false;
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.target === draft) pastPrompt = !entry.isIntersecting && entry.boundingClientRect.bottom < 0;
        if (entry.target === footer) atFooter = entry.isIntersecting;
      }
      const show = pastPrompt && !atFooter;
      $('dock').hidden = !show;
      $('dock').classList.toggle('on', show);
    });
    observer.observe(draft);
    observer.observe(footer);
  }
  filter();
  render();
  const hash = location.hash;
  if (hash.startsWith('#sample-')) {
    const card = $(hash.slice(1));
    if (card && cards.includes(card)) {
      if (card.hidden) { expanded = true; filter(); }
      card.scrollIntoView({block:'center'});
    }
  }
  if (hash.includes('dark')) document.documentElement.dataset.theme = 'dark';
  if (hash.includes('who')) toggleMeter(meters.querySelector('li.has'));
  if (hash.includes('all')) meters.classList.add('all');
  if (hash.includes('venue')) document.querySelector('[data-venue="领域期刊"]').click();
  if (hash.includes('open')) {
    document.querySelector('[data-mode="full"]').click();
    $('toggle').click();
  }
})();
