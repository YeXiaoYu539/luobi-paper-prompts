(function () {
  const $ = id => document.getElementById(id);
  const figures = JSON.parse($('data').textContent);
  const offlineImages = new URL('offline-images.js', document.currentScript.src).href;
  const byId = new Map(figures.map(figure => [figure.id, figure]));
  const featuredCount = figures.filter(figure => figure.featured).length;
  const gallery = $('gallery');
  const viewer = $('viewer');
  const picker = $('fig-picker');
  const search = $('fig-search');
  const direction = $('seg2');
  const tone = $('fig-tone');
  const allTypes = [...new Set(figures.map(figure => figure.大类))];
  const names = new Map(figures.map(figure => [
    figure.id,
    [figure.名称, figure.大类, figure.direction, figure.tone, ...figure.tasks, ...figure.fields,
      ...figure.配色.map(color => color.hex),
      ...figure.风格要点, figure.出处.标题, figure.出处.发表处, figure.出处.第一作者].join(' ').toLowerCase()
  ]));
  let scope = featuredCount ? 'featured' : 'all';
  let type = '';
  let results = [];
  let selected;
  let palette = 'original';
  let columnCount = 0;

  function esc(text) {
    return String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function ribbon(figure) {
    return '<span class="fig-colors" aria-hidden="true">' +
      figure.配色.map(color => '<i style="background:' + esc(color.hex) + '"></i>').join('') + '</span>';
  }

  function makeTile(figure) {
    const card = document.createElement('button');
    card.className = 'tile';
    card.dataset.id = figure.id;
    card.setAttribute('aria-haspopup', 'dialog');
    const source = [figure.出处.发表处, figure.出处.年份].filter(Boolean).join(' · ');
    card.innerHTML = '<span class="plate"><img alt="" loading="lazy"></span>' +
      '<span class="cap"><span class="nm s6">' + esc(figure.名称) + '</span>' +
      ribbon(figure) + '<span class="src">' + esc(source) + '</span></span>';
    const image = card.querySelector('img');
    image.width = figure.w;
    image.height = figure.h;
    image.src = figure.src;
    return card;
  }

  const tiles = new Map(figures.map(figure => [figure.id, makeTile(figure)]));
  // Keep each figure uncropped, placing the next image in the shortest column.
  function layout(force) {
    const count = innerWidth >= 1000 ? 3 : innerWidth >= 640 ? 2 : 1;
    if (!force && count === columnCount) return;
    columnCount = count;
    const columns = Array.from({length: count}, () => {
      const column = document.createElement('div');
      column.className = 'gcol';
      return column;
    });
    const heights = Array(count).fill(0);
    for (const figure of results) {
      const index = heights.indexOf(Math.min(...heights));
      columns[index].append(tiles.get(figure.id));
      heights[index] += figure.h / figure.w + 0.28;
    }
    gallery.replaceChildren(...columns);
  }

  function fillOptions(select, options) {
    const previous = select.value;
    select.options.length = 1;
    [...new Set(options)].filter(Boolean).forEach(label => select.add(new Option(label, label)));
    select.value = options.includes(previous) ? previous : '';
    select.disabled = select.options.length < 2;
  }

  function filter() {
    const terms = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    results = figures.filter(figure =>
      (scope === 'all' || figure.featured) &&
      (!type || type === figure.大类) &&
      (!direction.value || direction.value === figure.direction) &&
      (!tone.value || tone.value === figure.tone) &&
      terms.every(word => names.get(figure.id).includes(word))
    );
    $('seg').querySelectorAll('button').forEach(button => {
      button.setAttribute('aria-pressed', String(type === button.dataset.f));
    });
    $('fig-reset').hidden = !(terms.length || type || direction.value || tone.value);
    $('gcount').textContent = results.length + ' 张';
    $('gempty').hidden = results.length > 0;
    layout(true);
  }

  function setScope(value) {
    scope = value;
    document.querySelectorAll('[data-scope]').forEach(button => {
      button.setAttribute('aria-pressed', String(scope === button.dataset.scope));
    });
    const pool = figures.filter(figure => scope === 'all' || figure.featured);
    fillOptions(direction, pool.map(figure => figure.direction));
    fillOptions(tone, pool.map(figure => figure.tone));
    if (!pool.some(figure => type === figure.大类)) type = '';
    const availableTypes = allTypes.filter(label => pool.some(figure => figure.大类 === label));
    $('seg').innerHTML = ['', ...availableTypes].map(label =>
      '<button data-f="' + esc(label) + '">' + esc(label || '全部类型') + '</button>'
    ).join('');
    filter();
  }

  function reset() {
    search.value = direction.value = tone.value = type = '';
    filter();
  }

  $('featured-count').textContent = featuredCount;
  document.querySelector('[data-scope="featured"]').hidden = !featuredCount;
  document.querySelector('.fig-scope').hidden = !featuredCount || featuredCount === figures.length;
  document.querySelectorAll('[data-scope]').forEach(button => {
    button.addEventListener('click', () => setScope(button.dataset.scope));
  });
  $('seg').addEventListener('click', event => {
    const button = event.target.closest('[data-f]');
    if (!button) return;
    type = button.dataset.f;
    filter();
  });
  search.addEventListener('input', filter);
  direction.addEventListener('change', filter);
  tone.addEventListener('change', filter);
  $('fig-reset').addEventListener('click', () => {
    reset();
    search.focus();
  });
  $('fig-all').addEventListener('click', () => {
    reset();
    setScope('all');
    search.focus();
  });
  window.addEventListener('resize', () => layout(false));

  // A palette can follow the current figure, another figure, or the user's agent.
  function paletteSource() {
    return palette === 'original' ? selected : byId.get(palette);
  }

  function optionLabel(value) {
    if (value === 'auto') return '<span>让智能体搭配</span>';
    const original = value === 'original';
    const figure = original ? selected : byId.get(value);
    const name = original ? '原图配色 · ' + figure.tone : figure.名称;
    return ribbon(figure) + '<span>' + esc(name) + '</span>';
  }

  function renderPalette() {
    const source = paletteSource();
    $('chosen-pal').innerHTML = optionLabel(palette);
    viewer.querySelector('[data-copy="pal"]').hidden = !source;
    $('v-pal').innerHTML = source ? source.配色.map(color =>
      '<button data-hex="' + esc(color.hex) + '" title="复制 ' + esc(color.hex) + '">' +
      '<i style="background:' + esc(color.hex) + '"></i>' + esc(color.hex) + '</button>'
    ).join('') : '';
    const colors = source
      ? '参考配色：' + source.配色.map(color => color.hex).join('、') + '。'
      : '请根据内容自行搭配颜色。';
    const prompt = selected.brief.trim() + '\n' + colors;
    $('v-prompt').innerHTML = esc(prompt).replace(/【[^】]+】/g, '<span class="slot">$&</span>');
  }

  picker.addEventListener('toggle', () => {
    if (!picker.open) return;
    $('pal-query').value = '';
    renderChoices();
  });

  function renderChoices() {
    const words = $('pal-query').value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const matching = figures.filter(figure => words.every(word => names.get(figure.id).includes(word)));
    const choices = words.length ? [] : ['original','auto'];
    for (const figure of matching) {
      if (figure !== selected) choices.push(figure.id);
      else if (words.length) choices.push('original');
    }
    $('pal-count').textContent = matching.length ? matching.length + ' 组' : '未找到配色';
    $('pal-list').innerHTML = choices.map(value =>
      '<button data-pal="' + esc(value) + '" aria-pressed="' + (value === palette) + '">' +
      optionLabel(value) + '</button>'
    ).join('');
    $('pal-list').scrollTop = 0;
  }
  $('pal-query').addEventListener('input', renderChoices);

  function cite(figure) {
    const source = figure.出处;
    const title = esc(source.标题 || '原文');
    const paper = source.DOI
      ? '<a href="https://doi.org/' + esc(source.DOI) + '" target="_blank" rel="noopener">' + title + ' ↗</a>'
      : title;
    const license = source.协议 === 'CC BY 4.0'
      ? '<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>'
      : esc(source.协议 || '');
    return [esc(source.第一作者 || ''), paper, esc(source.发表处 || ''), esc(source.年份 || '')]
      .filter(Boolean).join('，') + '<br>' +
      [license, esc(figure.credit || ''), figure.sourceUrl ?
        '<a href="' + esc(figure.sourceUrl) + '" target="_blank" rel="noopener">查看原图 ↗</a>' : ''].filter(Boolean).join(' · ');
  }

  function zoom(expanded) {
    const label = expanded ? '返回配色与提示词' : '放大原图';
    viewer.classList.toggle('expanded', expanded);
    $('v-zoom').setAttribute('aria-pressed', String(expanded));
    $('v-zoom').setAttribute('aria-label', label);
    $('zoom-label').textContent = label;
    viewer.querySelector('.vbox').scrollTop = 0;
  }

  function showFigure(figure) {
    if (!viewer.open || palette === figure.id) palette = 'original';
    selected = figure;
    $('v-idx').textContent = (results.indexOf(figure) + 1) + ' / ' + results.length;
    for (const button of viewer.querySelectorAll('[data-step]')) button.disabled = results.length < 2;
    $('v-img').src = figure.src;
    $('v-img').alt = figure.名称;
    $('v-src').innerHTML = cite(figure);
    $('v-cat').textContent = [figure.大类, figure.direction].filter(Boolean).join(' · ');
    $('v-name').textContent = figure.名称;
    $('v-use').textContent = figure.风格要点[0] || '';
    $('v-style').innerHTML = figure.风格要点.slice(1).map(note => '<li>' + esc(note) + '</li>').join('');
    $('style-notes').hidden = figure.风格要点.length < 2;
    $('style-notes').open = picker.open = false;
    $('hint').textContent = '';
    renderPalette();
    if (!viewer.open) {
      document.body.classList.add('lock');
      viewer.showModal();
    }
    zoom(false);
    history.replaceState(null, '', '#' + figure.id);
  }

  function step(delta) {
    if (results.length < 2) return;
    const next = (results.indexOf(selected) + delta + results.length) % results.length;
    showFigure(results[next]);
  }

  let noticeTimer;
  function notify(message) {
    $('hint').textContent = message;
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => { $('hint').textContent = ''; }, 3200);
  }

  async function copyText(value, message) {
    try {
      await navigator.clipboard.writeText(value);
    } catch {
      const input = document.createElement('textarea');
      input.className = 'fig-copy-fallback';
      input.value = value;
      viewer.append(input);
      input.select();
      let copied = false;
      try { copied = document.execCommand('copy'); } catch {}
      if (!copied) {
        notify('文字已选中，请手动复制。');
        input.addEventListener('blur', () => input.remove(), {once: true});
        return;
      }
      input.remove();
    }
    notify(message);
  }

  async function pngBlob(figure) {
    if (location.protocol === 'file:' && !window.luobiImages) {
      await new Promise((resolve, reject) => {
        const script = document.createElement('script');
        script.src = offlineImages;
        script.onload = resolve;
        script.onerror = reject;
        document.head.append(script);
      });
    }
    const image = new Image();
    image.src = window.luobiImages?.[figure.id] || figure.src;
    await image.decode();
    const canvas = document.createElement('canvas');
    const pad = 24;
    canvas.width = image.naturalWidth + pad * 2;
    canvas.height = image.naturalHeight + pad * 2;
    const context = canvas.getContext('2d');
    context.fillStyle = '#fff';
    context.fillRect(0, 0, canvas.width, canvas.height);
    context.drawImage(image, pad, pad);
    const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/png'));
    if (!blob) throw new Error('无法生成 PNG');
    return blob;
  }

  async function copyImage(figure) {
    const png = pngBlob(figure);
    try {
      await navigator.clipboard.write([new ClipboardItem({'image/png': png})]);
      notify('图片已复制，可粘贴到智能体的对话框。');
    } catch {
      try {
        const link = document.createElement('a');
        link.href = URL.createObjectURL(await png);
        link.download = '落笔-' + figure.id + '.png';
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 30000);
        notify('已改为下载 PNG，请将图片拖进对话框。');
      } catch {
        notify('图片加载失败，请重新打开图样。');
      }
    }
  }

  gallery.addEventListener('click', event => {
    const tile = event.target.closest('.tile');
    if (tile) showFigure(byId.get(tile.dataset.id));
  });
  viewer.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (event.target === viewer || button?.hasAttribute('data-close')) {
      viewer.close();
      return;
    }
    if (!button) return;
    const {step: delta, pal, copy, hex} = button.dataset;
    if (delta) step(Number(delta));
    if (button.id === 'v-zoom' || button.id === 'zoom-label') zoom(!viewer.classList.contains('expanded'));
    if (pal) {
      palette = pal;
      renderPalette();
      picker.open = false;
      picker.querySelector('summary').focus({preventScroll: true});
    }
    if (copy === 'prompt') copyText($('v-prompt').textContent, '提示词已复制。');
    if (copy === 'img') copyImage(selected);
    if (copy === 'pal') {
      const source = paletteSource();
      copyText(source.配色.map(color => color.hex).join(' '), '配色已复制。');
    }
    if (hex) copyText(hex, hex + ' 已复制。');
  });
  viewer.addEventListener('keydown', event => {
    if (event.key === 'Escape' && (picker.open || viewer.classList.contains('expanded'))) {
      event.preventDefault();
      if (picker.open) {
        picker.open = false;
        picker.querySelector('summary').focus();
      } else zoom(false);
    }
    if (picker.open || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === 'ArrowLeft') step(-1);
    if (event.key === 'ArrowRight') step(1);
  });
  viewer.addEventListener('close', () => {
    document.body.classList.remove('lock');
    const hash = type ? '#cat=' + encodeURIComponent(type) : '';
    history.replaceState(null, '', location.pathname + location.search + hash);
  });

  function fromHash() {
    let hash;
    try { hash = decodeURIComponent(location.hash.slice(1)); } catch { return; }
    if (hash === 'all') {
      reset();
      setScope('all');
    } else if (byId.has(hash)) {
      const figure = byId.get(hash);
      if (!results.includes(figure)) {
        reset();
        setScope('all');
      }
      showFigure(figure);
    } else if (hash.startsWith('cat=') && allTypes.includes(hash.slice(4))) {
      if (viewer.open) viewer.close();
      reset();
      type = hash.slice(4);
      setScope('all');
    }
  }
  // 页脚跳转即使目标和地址栏的散列相同，也应清除旧筛选并回到图样墙顶部。
  document.querySelectorAll('.foot a[href^="figures.html"]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      const all = link.hash === '#all';
      reset();
      setScope(all ? 'all' : 'featured');
      history.replaceState(null, '', location.pathname + location.search + link.hash);
      document.querySelector('.fig-scope [aria-pressed="true"]').focus({preventScroll: true});
      window.scrollTo({top: 0});
    });
  });
  setScope(scope);
  fromHash();
  window.addEventListener('hashchange', fromHash);
})();
