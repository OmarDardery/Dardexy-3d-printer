// Dardexy site: theme, search, build sequence on the home page, parts list, guide progress.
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
  window.dispatchEvent(new Event('dx-theme'));
}
let mode = null;
try { mode = localStorage.getItem('dx-theme'); } catch { /* private mode */ }
if (!MODES.includes(mode)) mode = 'system';
applyMode(mode);
$('[data-theme-toggle]')?.addEventListener('click', () => {
  mode = MODES[(MODES.indexOf(mode) + 1) % 3];
  try { mode === 'system' ? localStorage.removeItem('dx-theme') : localStorage.setItem('dx-theme', mode); } catch { /* */ }
  applyMode(mode); toast('Theme: ' + mode);
});

// ------------------------------------------------------------------ bed size: stay on the same step or part
for (const a of $$('[data-size-link]')) a.addEventListener('click', () => { a.href = a.href.split('#')[0] + location.hash; });

// ------------------------------------------------------------------ copy
async function copy(text, btn) {
  try { await navigator.clipboard.writeText(text); } catch {
    const ta = Object.assign(document.createElement('textarea'), { value: text });
    document.body.append(ta); ta.select(); document.execCommand('copy'); ta.remove();
  }
  btn?.classList.add('copied'); setTimeout(() => btn?.classList.remove('copied'), 1200);
  toast('Copied');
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
/** The part of a long text around the first word searched for. */
function snippet(text, words) {
  const at = Math.min(...words.map(w => text.toLowerCase().indexOf(w)).filter(i => i >= 0));
  return Number.isFinite(at) && at > 60 ? '…' + text.slice(text.indexOf(' ', at - 40) + 1) : text;
}
function render() {
  if (!index) return;   // still loading; openK renders once the index arrives
  const q = kin.value.trim().toLowerCase();
  const words = q.split(/\s+/).filter(Boolean);
  results = !words.length ? index.filter(i => i.s === 'Page' || i.s.startsWith('Guide, phase')).slice(0, 16)
    : index.map(i => [score(i, words), i]).filter(([s]) => s >= 0).sort((a, b) => b[0] - a[0]).slice(0, 30).map(([, i]) => i);
  sel = 0;
  klist.innerHTML = results.length ? '' : '<li class="none">Nothing found. Try a part name, a size or a word from a step.</li>';
  results.forEach((r, n) => {
    const li = document.createElement('li');
    const a = document.createElement('a');
    a.href = home + r.h; a.id = 'kr' + n; a.setAttribute('role', 'option');
    a.innerHTML = '<b></b><em></em><small></small>';
    a.querySelector('b').textContent = r.t;
    a.querySelector('small').textContent = snippet(r.d || '', words);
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
  else if (e.key === 'Enter' && document.activeElement === kin) { const a = $('#kr' + sel); if (a) { e.preventDefault(); a.click(); } }
  else if (e.key === 'Tab') {                              // keep focus inside the open dialog
    const stops = $$('input, button, a', kbar).filter(x => x.offsetParent), i = stops.indexOf(document.activeElement) + (e.shiftKey ? -1 : 1);
    e.preventDefault(); stops[(i + stops.length) % stops.length].focus();
  }
});

// ------------------------------------------------------------------ home
if (document.body.classList.contains('home')) {
  // the 3D model used to be the root page: send its old links on
  if (['#tool', '#gantry', '#motors', '#tensioners'].includes(location.hash)) location.replace('viewer/' + location.hash);
  const items = $$('[data-stage]'), pics = $$('[data-pic]');
  const show = li => {
    items.forEach(x => x.classList.toggle('on', x === li));
    pics.forEach(p => p.classList.toggle('on', p.dataset.pic === li.dataset.stage));
  };
  // the phase nearest the reading line (below the picture on a phone) decides what is drawn
  const pick = () => {
    const line = innerHeight * (innerWidth <= 760 ? .62 : .5);
    let best = items[0];
    for (const li of items) if (li.getBoundingClientRect().top <= line) best = li;
    if (!best.classList.contains('on')) show(best);
  };
  let queued = 0;
  const later = () => { queued ||= requestAnimationFrame(() => { queued = 0; pick(); }); };
  addEventListener('scroll', later, { passive: true });
  addEventListener('resize', later);
  items.forEach(li => $('a', li).addEventListener('focus', () => show(li)));
  pick();
}

// ------------------------------------------------------------------ parts
if (document.body.classList.contains('bom')) {
  const have = new Set(store.get('dx-have' + sfx, []));
  const rows = $$('[data-row]');
  const q = $('[data-bom-q]'), storeF = $('[data-store-f]'), hideHave = $('[data-hide-have]'), hideEnc = $('[data-hide-enc]'), byStore = $('[data-by-store]');
  const homes = new Map(rows.map(r => [r, r.parentElement]));      // where each row lives when grouped by stage
  const secs = $('[data-secs]'), stores = $('[data-stores]');
  hideEnc.checked = store.get('dx-hide-enc', false);
  let src = '';
  const text = new Map(rows.map(r => [r, ($('.what', r).textContent + ' ' + $('.get', r).textContent + ' ' + r.dataset.section).toLowerCase()]));

  const filter = () => {
    const words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const r of rows) {
      const ok = (!src || r.dataset.src === src) && (!storeF.value || r.dataset.store === storeF.value) &&
        (!hideHave.checked || !have.has(r.dataset.row)) && (!hideEnc.checked || r.dataset.tag !== 'enc') && words.every(w => text.get(r).includes(w));
      r.hidden = !ok;
      if (ok) shown++;
    }
    for (const box of $$('[data-plate], [data-sec]')) {
      const n = $$('[data-row]', box).filter(r => !r.hidden).length;
      box.hidden = !n;
      const c = $('[data-sec-count]', box);
      if (c) c.textContent = n === 1 ? '1 line' : n + ' lines';
    }
    const narrowed = shown < rows.length;
    $('[data-bom-empty]').hidden = shown > 0;
    $('[data-bom-summary]').textContent = narrowed ? `Showing ${shown} of ${rows.length} lines` : '';
    $('[data-more]').classList.toggle('used', Boolean(storeF.value || hideHave.checked || hideEnc.checked || byStore.checked));
  };
  const sync = () => {
    for (const r of rows) {
      const on = have.has(r.dataset.row);
      r.classList.toggle('have', on);
      $('input[data-have]', r).checked = on;
    }
    const n = rows.filter(r => have.has(r.dataset.row)).length;
    $('[data-have-count]').textContent = `${n} of ${rows.length} collected`;
    $('[data-have-bar]').style.width = (100 * n / rows.length) + '%';
    filter();
  };
  const group = () => {
    stores.replaceChildren();
    if (byStore.checked) {
      const groups = new Map();
      const name = r => r.dataset.src === 'buy' ? r.dataset.store || 'Any shop' : { reuse: 'You already have', make: r.dataset.store || 'Cut yourself', print: 'Print' }[r.dataset.src];
      for (const r of rows) { const k = name(r); groups.has(k) || groups.set(k, []); groups.get(k).push(r); }
      for (const [k, list] of [...groups].sort((a, b) => (a[0] === 'Print') - (b[0] === 'Print') || a[0].localeCompare(b[0]))) {
        const sec = document.createElement('section');
        sec.className = 'sec'; sec.dataset.sec = '';
        sec.innerHTML = '<div class="sec-head"><h2></h2><span data-sec-count></span></div><ul class="rows"></ul>';
        $('h2', sec).textContent = k; $('ul', sec).append(...list); stores.append(sec);
      }
    } else for (const r of rows) homes.get(r).append(r);
    secs.hidden = byStore.checked; stores.hidden = !byStore.checked;
    filter();
  };
  rows.forEach(r => $('input[data-have]', r).addEventListener('change', e => {
    e.target.checked ? have.add(r.dataset.row) : have.delete(r.dataset.row);
    store.set('dx-have' + sfx, [...have]); sync();
  }));
  q.addEventListener('input', filter); storeF.addEventListener('change', filter); hideHave.addEventListener('change', filter);
  byStore.addEventListener('change', group);
  hideEnc.addEventListener('change', () => { store.set('dx-hide-enc', hideEnc.checked); filter(); });
  $$('[data-src-f]').forEach(b => b.addEventListener('click', () => {
    src = b.dataset.srcF;
    $$('[data-src-f]').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    filter();
  }));
  const more = $('[data-more]');
  document.addEventListener('click', e => { if (more.open && !more.contains(e.target)) more.open = false; });
  more.addEventListener('keydown', e => { if (e.key === 'Escape') { more.open = false; $('summary', more).focus(); } });
  $('[data-csv]').addEventListener('click', () => {
    const esc = v => /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
    const lines = [['Section', 'Qty', 'Buy', 'Item', 'Spec / used in', 'Note', 'Type', 'Source', 'SKU / file', 'Have']];
    const type = { buy: 'Buy', reuse: 'Reuse', make: 'Cut', print: 'Print' };
    for (const r of rows.filter(r => !r.hidden)) {
      const d = r.dataset;
      lines.push([d.section, d.qty, d.buy, $('.what b', r).textContent, d.spec, d.note, type[d.src], d.store, d.sku, have.has(d.row) ? 'yes' : '']);
    }
    const blob = new Blob(['\ufeff' + lines.map(l => l.map(v => esc(String(v).trim())).join(',')).join('\n')], { type: 'text/csv' });
    const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(blob), download: `dardexy-bom-${size}mm.csv` });
    a.click(); URL.revokeObjectURL(a.href); toast('List saved');
  });
  sync();
  // side list follows the section being read
  const links = $$('.side-nav a'), io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) links.forEach(a => a.classList.toggle('active', a.hash === '#' + e.target.id));
  }), { rootMargin: '-20% 0px -75% 0px' });
  $$('[data-sec]', secs).forEach(x => io.observe(x));
  // links such as #motion-3 (search results) point at a row
  const goRow = () => {
    const r = rows.find(x => '#' + x.dataset.row === location.hash);
    $$('.row.hit').forEach(x => x.classList.remove('hit'));
    if (r) { r.classList.add('hit'); r.scrollIntoView({ block: 'center' }); }
  };
  addEventListener('hashchange', goRow); goRow();
}

// ------------------------------------------------------------------ guide: one phase at a time
if (document.body.classList.contains('guide')) {
  const done = new Set(store.get('dx-done' + sfx, []));
  const steps = $$('[data-step]'), phases = $$('[data-phase]'), contents = $('[data-contents]');
  const fold = (s, open) => { $('[data-fold]', s).setAttribute('aria-expanded', String(open)); $('.step-body', s).hidden = !open; };
  const sync = () => {
    for (const s of steps) { const on = done.has(s.dataset.step); s.classList.toggle('done', on); $('input', s).checked = on; }
    const n = steps.filter(s => done.has(s.dataset.step)).length;
    $('[data-guide-count]').textContent = `${n} of ${steps.length} steps done`;
    $('[data-guide-bar]').style.width = (100 * n / steps.length) + '%';
    $('[data-guide-reset]').hidden = !n;
    for (const p of phases) {
      const id = p.dataset.phase, ps = $$('[data-step]', p), d = ps.filter(s => done.has(s.dataset.step)).length, full = d === ps.length;
      $(`[data-phase-count="${id}"]`).textContent = `${d} of ${ps.length} done`;
      const c = $(`[data-toc-count="${id}"]`), ring = $(`[data-ring="${id}"]`);
      c.textContent = full ? 'Done' : d ? `${d} of ${ps.length} done` : `${ps.length} steps`;
      c.closest('li').classList.toggle('full', full);
      ring.style.setProperty('--p', 100 * d / ps.length); ring.classList.toggle('full', full);
    }
    const next = steps.find(s => !done.has(s.dataset.step)), go = $('[data-resume]');
    if (n && next) {
      go.href = '#' + next.dataset.step;
      go.firstChild.textContent = `Continue: ${$('[data-fold] span:last-child', next).textContent} `;
    } else { go.href = '#prepare'; go.firstChild.textContent = n ? 'All steps done. Read again ' : 'Start with phase 1 '; }
  };
  steps.forEach(s => {
    $('input', s).addEventListener('change', e => {
      const on = e.target.checked;
      on ? done.add(s.dataset.step) : done.delete(s.dataset.step);
      store.set('dx-done' + sfx, [...done]); sync(); fold(s, !on);
    });
    $('[data-fold]', s).addEventListener('click', () => fold(s, $('.step-body', s).hidden));
    if (done.has(s.dataset.step)) fold(s, false);
  });

  // The address decides what is shown: nothing or #phases = contents, #z = a phase, #z-3 = a step in it.
  const route = first => {
    const id = decodeURIComponent(location.hash.slice(1)), el = id ? document.getElementById(id) : null;
    const view = el?.closest('[data-phase]') || contents, step = el?.closest('[data-step]');
    for (const v of [contents, ...phases]) v.toggleAttribute('data-off', v !== view);
    if (view !== contents) {                                     // its title is the only one on screen
      $('h2', view).setAttribute('aria-level', '1'); $$('h3', view).forEach(h => h.setAttribute('aria-level', '2'));
    }
    for (const a of $$('[data-side]')) a.classList.toggle('active', a.dataset.side === view.id);
    if (step) fold(step, true);
    const deep = el && el !== view && view.contains(el);
    if (deep) el.scrollIntoView({ block: 'start', behavior: 'instant' });
    else if (!first || el) {
      scrollTo({ top: innerWidth <= 760 && !first ? view.getBoundingClientRect().top + scrollY - 12 : 0, behavior: 'instant' });
      if (!first) $('h1, h2', view).focus({ preventScroll: true });
    }
    document.title = (view === contents ? '' : $('h2', view).textContent + ', ') + 'Dardexy build guide' + (size === '300' ? '' : ' (200 mm)');
  };
  addEventListener('hashchange', () => route(false));
  // pressing a link to the phase already open should still go to its top
  document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (a && a.hash === location.hash) route(false); });

  const ask = $('[data-ask]');
  $('[data-guide-reset]').addEventListener('click', () => { ask.returnValue = ''; ask.showModal(); });
  ask.addEventListener('close', () => {
    if (ask.returnValue !== 'yes') return;
    done.clear(); store.set('dx-done' + sfx, []); steps.forEach(s => fold(s, true)); sync();
  });

  // a phone lying next to the printer should not lock itself
  const wake = $('[data-wake]');
  if ('wakeLock' in navigator) {
    let lock = null, want = false;
    const set = async on => {
      try { if (on) lock = await navigator.wakeLock.request('screen'); else { await lock?.release(); lock = null; } } catch { want = false; toast('Your browser did not allow it'); }
      wake.setAttribute('aria-pressed', String(want)); wake.textContent = want ? 'Screen stays on' : 'Keep screen on';
    };
    wake.hidden = false;
    wake.addEventListener('click', () => { want = !want; set(want); });
    document.addEventListener('visibilitychange', () => { if (want && document.visibilityState === 'visible') set(true); });
  }
  sync(); route(true);
}
