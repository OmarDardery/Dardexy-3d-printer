// Dardexy site: theme, menu, ⌘K search, BOM filters and checklist, guide progress.
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const root = document.body.dataset.root || './';
const size = document.body.dataset.size || '300';      // 300 | 200 bed variant
const sfx = size === '300' ? '' : '-' + size;           // per-size progress keys
const home = root + (size === '300' ? '' : size + '/');  // root of this size's pages
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode */ } }
};

function toast(msg) {
  let t = $('.toast');
  if (!t) { t = document.createElement('div'); t.className = 'toast'; t.setAttribute('role', 'status'); document.body.append(t); }
  t.textContent = msg; t.classList.add('show');
  clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove('show'), 1600);
}

// ------------------------------------------------------------------ theme
const MODES = ['system', 'light', 'dark'];
function applyMode(mode) {
  const el = document.documentElement;
  if (mode === 'system') delete el.dataset.theme; else el.dataset.theme = mode;
  const btn = $('[data-theme-toggle]');
  if (btn) { btn.dataset.mode = mode; btn.setAttribute('aria-label', 'Theme: ' + mode); btn.title = 'Theme: ' + mode; }
  for (const s of $$('source[data-theme-src]')) s.media = mode === 'system' ? '(prefers-color-scheme: dark)' : mode === 'dark' ? 'all' : 'not all';
  window.dispatchEvent(new Event('dx-theme'));
}
let mode = localStorage.getItem('dx-theme');
if (!MODES.includes(mode)) mode = 'system';
applyMode(mode);
$('[data-theme-toggle]')?.addEventListener('click', () => {
  mode = MODES[(MODES.indexOf(mode) + 1) % 3];
  try { mode === 'system' ? localStorage.removeItem('dx-theme') : localStorage.setItem('dx-theme', mode); } catch { /* */ }
  applyMode(mode); toast('Theme: ' + mode);
});

// ------------------------------------------------------------------ mobile menu
const menu = $('[data-menu]'), nav = $('.nav');
nav?.addEventListener('click', e => { if (e.target.closest('a')) { nav.classList.remove('open'); menu?.setAttribute('aria-expanded', 'false'); } });
menu?.addEventListener('click', () => {
  const open = nav.classList.toggle('open');
  menu.setAttribute('aria-expanded', String(open));
});

// ------------------------------------------------------------------ copy
async function copy(text, btn) {
  try { await navigator.clipboard.writeText(text); } catch {
    const ta = Object.assign(document.createElement('textarea'), { value: text });
    document.body.append(ta); ta.select(); document.execCommand('copy'); ta.remove();
  }
  btn?.classList.add('copied'); setTimeout(() => btn?.classList.remove('copied'), 1200);
  toast('Copied to clipboard');
}
for (const b of $$('[data-copy]')) b.addEventListener('click', () => copy(b.dataset.copy, b));
for (const b of $$('[data-copy-target]')) b.addEventListener('click', () => copy($('#' + b.dataset.copyTarget).innerText, b));

// ------------------------------------------------------------------ ⌘K search
const kbar = $('[data-kbar]'), kin = $('[data-kbar-input]'), klist = $('[data-kbar-list]');
let index = null, results = [], sel = 0, lastFocus = null;
async function loadIndex() {
  if (!index) index = await fetch(root + 'assets/search' + sfx + '.json').then(r => r.json()).catch(() => []);
  return index;
}
function score(item, words) {
  const t = item.t.toLowerCase(), all = (item.t + ' ' + item.s + ' ' + (item.d || '')).toLowerCase();
  let s = 0;
  for (const w of words) {
    if (!all.includes(w)) return -1;
    s += t.startsWith(w) ? 4 : t.includes(w) ? 2 : 1;
  }
  return s;
}
function render() {
  if (!index) return;   // still loading; openK renders once the index arrives
  const q = kin.value.trim().toLowerCase();
  const words = q.split(/\s+/).filter(Boolean);
  results = !words.length ? index.filter(i => i.s === 'Page' || i.s.startsWith('Guide · phase')).slice(0, 16)
    : index.map(i => [score(i, words), i]).filter(([s]) => s >= 0).sort((a, b) => b[0] - a[0]).slice(0, 30).map(([, i]) => i);
  sel = 0;
  klist.innerHTML = results.length ? '' : '<li class="none">No results</li>';
  results.forEach((r, n) => {
    const li = document.createElement('li');
    const a = document.createElement('a');
    a.href = home + r.h; a.id = 'kr' + n; a.setAttribute('role', 'option');
    a.innerHTML = '<b></b><small></small><em></em>';
    a.querySelector('b').textContent = r.t;
    a.querySelector('small').textContent = r.d || '';
    a.querySelector('em').textContent = r.s;
    a.addEventListener('mousemove', () => { if (sel !== n) { sel = n; mark(); } });
    a.addEventListener('click', closeK);
    li.append(a); klist.append(li);
  });
  mark();
}
function mark() {
  $$('a', klist).forEach((a, n) => a.setAttribute('aria-selected', String(n === sel)));
  const cur = $('#kr' + sel); cur?.scrollIntoView({ block: 'nearest' });
  kin.setAttribute('aria-activedescendant', cur ? cur.id : '');
}
async function openK() {
  lastFocus = document.activeElement;
  kbar.hidden = false; document.body.classList.add('kbar-open');
  kin.value = ''; kin.focus();
  await loadIndex(); render();
}
function closeK() { kbar.hidden = true; document.body.classList.remove('kbar-open'); lastFocus?.focus?.(); }
$$('[data-kbar-open]').forEach(b => b.addEventListener('click', openK));
$$('[data-kbar-close]').forEach(b => b.addEventListener('click', closeK));
kin?.addEventListener('input', render);
document.addEventListener('keydown', e => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); kbar.hidden ? openK() : closeK(); return; }
  if (e.key === '/' && kbar.hidden && !/input|textarea|select/i.test(document.activeElement.tagName)) { e.preventDefault(); openK(); return; }
  if (kbar.hidden) return;
  if (e.key === 'Escape') closeK();
  else if (e.key === 'ArrowDown') { e.preventDefault(); sel = Math.min(sel + 1, results.length - 1); mark(); }
  else if (e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(sel - 1, 0); mark(); }
  else if (e.key === 'Enter') { const a = $('#kr' + sel); if (a) { e.preventDefault(); a.click(); location.href = a.href; } }
});

// ------------------------------------------------------------------ scroll spy (side navs)
function spy(sections, links) {
  if (!sections.length) return;
  const byId = new Map(links.map(a => [a.getAttribute('href').slice(1), a]));
  const io = new IntersectionObserver(entries => {
    for (const e of entries) if (e.isIntersecting) {
      links.forEach(a => a.classList.remove('active'));
      const a = byId.get(e.target.id);
      if (a) { a.classList.add('active'); a.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
    }
  }, { rootMargin: '-30% 0px -65% 0px' });
  sections.forEach(s => io.observe(s));
}

// ------------------------------------------------------------------ BOM
if (document.body.classList.contains('bom')) {
  const have = new Set(store.get('dx-have' + sfx, []));
  const rows = $$('tr[data-row]');
  const q = $('[data-bom-q]'), storeF = $('[data-store-f]'), hideHave = $('[data-hide-have]'), hideEnc = $('[data-hide-enc]');
  hideEnc.checked = store.get('dx-hide-enc', false);
  let src = '';
  const sync = () => {
    for (const r of rows) {
      const on = have.has(r.dataset.row);
      r.classList.toggle('have', on);
      $('input[data-have]', r).checked = on;
    }
    const n = rows.filter(r => have.has(r.dataset.row)).length;
    $('[data-have-count]').textContent = `${n} / ${rows.length}`;
    $('[data-have-bar]').style.width = (100 * n / rows.length) + '%';
    filter();
  };
  const filter = () => {
    const words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const r of rows) {
      const text = r.textContent.toLowerCase();
      const ok = (!src || r.dataset.src === src) && (!storeF.value || r.dataset.store === storeF.value) &&
        (!hideHave.checked || !have.has(r.dataset.row)) && (!hideEnc.checked || r.dataset.tag !== 'enc') && words.every(w => text.includes(w));
      r.hidden = !ok;
      if (ok) shown++;
    }
    for (const s of $$('[data-sec]')) s.hidden = !$$('tr[data-row]', s).some(r => !r.hidden);
    $('[data-bom-empty]').hidden = shown > 0;
    $('[data-bom-summary]').textContent = `${shown} items shown`;
  };
  rows.forEach(r => $('input[data-have]', r).addEventListener('change', e => {
    e.target.checked ? have.add(r.dataset.row) : have.delete(r.dataset.row);
    store.set('dx-have' + sfx, [...have]); sync();
  }));
  q.addEventListener('input', filter); storeF.addEventListener('change', filter); hideHave.addEventListener('change', filter);
  hideEnc.addEventListener('change', () => { store.set('dx-hide-enc', hideEnc.checked); filter(); });
  $$('[data-src-f]').forEach(b => b.addEventListener('click', () => {
    src = b.dataset.srcF;
    $$('[data-src-f]').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    filter();
  }));
  $('[data-csv]').addEventListener('click', () => {
    const esc = v => /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
    const lines = [['Section', 'Qty', 'Buy', 'Item', 'Spec / used in', 'Note', 'Type', 'Source', 'SKU / file', 'Have']];
    for (const r of rows.filter(r => !r.hidden)) {
      const c = r.cells, buy = $('.buy', c[1]), sku = $('.sku', c[3]);
      lines.push([r.closest('[data-sec]').querySelector('h2').textContent, c[1].firstChild.textContent,
        buy ? buy.textContent.replace(/^buy /, '') : '', $('b', c[2]).textContent,
        $$('.row-spec', c[2]).map(e => e.textContent).join(' · '), $('.row-note', c[2])?.textContent || '', $('.badge', c[2]).textContent,
        r.dataset.store || c[3].firstChild.textContent, sku ? (sku.href || sku.textContent) : '',
        have.has(r.dataset.row) ? 'yes' : '']);
    }
    const blob = new Blob(['﻿' + lines.map(l => l.map(v => esc(String(v).trim())).join(',')).join('\n')], { type: 'text/csv' });
    const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(blob), download: `dardexy-bom-${size}mm.csv` });
    a.click(); URL.revokeObjectURL(a.href); toast('BOM exported');
  });
  sync();
  spy($$('[data-sec]'), $$('.side-nav a'));
}

// ------------------------------------------------------------------ guide
if (document.body.classList.contains('guide')) {
  const done = new Set(store.get('dx-done' + sfx, []));
  const steps = $$('[data-step]');
  const sync = () => {
    for (const s of steps) { const on = done.has(s.dataset.step); s.classList.toggle('done', on); $('input', s).checked = on; }
    const n = steps.filter(s => done.has(s.dataset.step)).length;
    $('[data-guide-count]').textContent = `${n} / ${steps.length}`;
    $('[data-guide-bar]').style.width = (100 * n / steps.length) + '%';
    const chip = $('[data-guide-chip]');
    if (chip) {
      const next = steps.find(s => !done.has(s.dataset.step));
      $('[data-guide-chip-count]').textContent = `${n} / ${steps.length}`;
      chip.href = next ? '#' + next.dataset.step : '#';
      chip.lastElementChild.textContent = next ? 'Continue →' : 'All done';
    }
    for (const p of $$('[data-phase]')) {
      const ps = $$('[data-step]', p), d = ps.filter(s => done.has(s.dataset.step)).length;
      $(`[data-phase-count="${p.dataset.phase}"]`).textContent = `${d}/${ps.length}`;
      $(`[data-ring="${p.dataset.phase}"]`).style.setProperty('--p', Math.round(100 * d / ps.length));
    }
  };
  steps.forEach(s => $('input', s).addEventListener('change', e => {
    e.target.checked ? done.add(s.dataset.step) : done.delete(s.dataset.step);
    store.set('dx-done' + sfx, [...done]); sync();
  }));
  $('[data-guide-reset]').addEventListener('click', () => {
    if (!confirm('Clear all guide progress?')) return;
    done.clear(); store.set('dx-done' + sfx, []); sync();
  });
  sync();
  spy($$('[data-phase]'), $$('.guide-nav a'));
}
