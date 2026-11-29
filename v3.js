/* Seoul Glow V3 — routine builder, jump nav, saved checklist, recently viewed, smart guide filter. */
(function () {
  'use strict';
  var doc = document;
  var CHECK_KEY = 'glow.checklist.v3';
  var RECENT_KEY = 'glow.recent.v3';
  var ROUTINE_KEY = 'glow.routine.v3';
  var WISH_KEY = 'glow.wishlist.v1';

  function store(key, fallback) {
    var v = fallback;
    try { var raw = localStorage.getItem(key); if (raw) v = JSON.parse(raw); } catch (e) {}
    return v;
  }
  function save(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); return true; } catch (e) { return false; }
  }
  function slug(text) {
    return String(text).toLowerCase().replace(/[^a-z0-9가-힣]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
  }

  /* ---------------- jump nav ---------------- */
  function buildJumpNav() {
    // Not on the homepage: it is a hub page, not a long article.
    if (/(^|\/)index\.html$|\/$/.test(location.pathname)) return;
    var main = doc.querySelector('main');
    if (!main) return;
    var skip = '.v3-takeaways, .v3-recent, .v3-checklist, .read-next, .related-guides, .saved-dock, .share-bar, .ad-slot, .post-nav, .v3-routine-dock, footer';
    var heads = [].slice.call(main.querySelectorAll('h2')).filter(function (h) {
      return !h.closest(skip) && h.textContent.trim().length > 1;
    });
    if (heads.length < 3) return;

    var nav = doc.createElement('nav');
    nav.className = 'v3-jump notranslate';
    nav.setAttribute('aria-label', 'On this page');
    var title = doc.createElement('p');
    title.className = 'v3-jump-title';
    title.textContent = 'On this page';
    var links = doc.createElement('div');
    links.className = 'v3-jump-links';
    nav.append(title, links);

    heads.forEach(function (h, i) {
      if (!h.id) h.id = 'v3-sec-' + (slug(h.textContent) || i);
      var a = doc.createElement('a');
      a.href = '#' + h.id;
      a.textContent = h.textContent.trim().replace(/\s+/g, ' ');
      links.appendChild(a);
    });
    var anchor = doc.querySelector('.v3-takeaways') || main.firstElementChild;
    if (anchor && anchor.parentNode) anchor.parentNode.insertBefore(nav, anchor.nextSibling);

    var items = [].slice.call(links.children);
    if ('IntersectionObserver' in window) {
      var seen = new WeakMap();
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { seen.set(en.target, en.isIntersecting); });
        var active = heads.filter(function (h) { return seen.get(h); })[0];
        if (active) items.forEach(function (a) {
          a.setAttribute('aria-current', a.getAttribute('href') === '#' + active.id ? 'true' : 'false');
        });
      }, { rootMargin: '-72px 0px -60% 0px', threshold: 0 });
      heads.forEach(function (h) { io.observe(h); });
    }
  }

  /* ---------------- saved checklist ---------------- */
  function initChecklists() {
    var all = store(CHECK_KEY, {});
    [].slice.call(doc.querySelectorAll('[data-v3-checklist]')).forEach(function (box) {
      var id = box.getAttribute('data-v3-checklist');
      var boxes = [].slice.call(box.querySelectorAll('input[data-check]'));
      var status = box.querySelector('.v3-check-status');
      var saved = all[id] || {};
      function paint() {
        var done = boxes.filter(function (b) { return b.checked; }).length;
        if (status) status.textContent = done + ' of ' + boxes.length + ' done' +
          (done === boxes.length ? ' — you are ready.' : '');
      }
      boxes.forEach(function (b) {
        b.checked = !!saved[b.getAttribute('data-check')];
        b.addEventListener('change', function () {
          saved[b.getAttribute('data-check')] = b.checked;
          all[id] = saved; save(CHECK_KEY, all); paint();
        });
      });
      var reset = box.querySelector('.v3-check-reset');
      if (reset) reset.addEventListener('click', function () {
        boxes.forEach(function (b) { b.checked = false; });
        saved = {}; all[id] = saved; save(CHECK_KEY, all); paint();
      });
      paint();
    });
  }

  /* ---------------- recent ---------------- */
  function currentPath() {
    var p = decodeURIComponent(location.pathname);
    return p.replace(/\/index\.html$/, '/');
  }
  function initRecent() {
    var path = currentPath();
    var isGuide = /\.html$/.test(path) && !/index\.html$|\/about|contact|privacy/.test(path);
    var list = store(RECENT_KEY, []);
    if (!Array.isArray(list)) list = [];
    if (isGuide) {
      var h1 = doc.querySelector('main h1');
      var title = h1 ? h1.textContent.trim() : doc.title.replace(/\s*\|.*$/, '');
      list = list.filter(function (x) { return x && x.path !== path; });
      list.unshift({ path: path, href: './' + path.split('/').pop(), title: title, t: Date.now() });
      list = list.slice(0, 8);
      save(RECENT_KEY, list);
    }
    [].slice.call(doc.querySelectorAll('[data-v3-recent]')).forEach(function (rail) {
      var shown = list.filter(function (x) { return x.path !== path; }).slice(0, 5);
      if (!shown.length) { rail.hidden = true; return; }
      var ul = doc.createElement('ul');
      ul.className = 'v3-recent-list';
      shown.forEach(function (item) {
        var li = doc.createElement('li'), a = doc.createElement('a'), small = doc.createElement('small');
        a.href = item.href; a.textContent = item.title; small.textContent = 'Open';
        a.appendChild(small); li.appendChild(a); ul.appendChild(li);
      });
      [].slice.call(rail.querySelectorAll('.v3-recent-list')).forEach(function (n) { n.remove(); });
      rail.appendChild(ul);
      rail.hidden = false;
    });
  }

  /* ---------------- routine builder ---------------- */
  function initRoutine() {
    var picks = [].slice.call(doc.querySelectorAll('.pick h3, [data-v3-routine-name]'));
    if (!picks.length) return;
    var routine = store(ROUTINE_KEY, []);
    if (!Array.isArray(routine)) routine = [];
    var pageTitle = (doc.querySelector('main h1') || {}).textContent || doc.title;
    pageTitle = pageTitle.trim().split(':')[0];

    var dock = doc.createElement('div');
    dock.className = 'v3-routine-dock';
    dock.innerHTML =
      '<div class="v3-routine-panel" id="v3-routine-panel" hidden>' +
      '<div class="v3-routine-head"><strong>My K-beauty routine</strong>' +
      '<button type="button" class="v3-routine-remove" data-close aria-label="Close routine">✕</button></div>' +
      '<p class="v3-routine-empty">Nothing added yet. Tap “Add to my routine” on a product you are considering.</p>' +
      '<div class="v3-routine-body"></div>' +
      '<div class="v3-routine-actions"><button type="button" class="v3-routine-copy">Copy list for the store</button>' +
      '<button type="button" class="v3-routine-clear">Clear routine</button></div></div>' +
      '<button type="button" class="v3-routine-toggle" aria-expanded="false" aria-controls="v3-routine-panel">🧴 My routine (0)</button>';
    doc.body.appendChild(dock);

    var panel = dock.querySelector('.v3-routine-panel');
    var toggle = dock.querySelector('.v3-routine-toggle');
    var body = dock.querySelector('.v3-routine-body');
    var empty = dock.querySelector('.v3-routine-empty');

    function render() {
      toggle.textContent = '🧴 My routine (' + routine.length + ')';
      toggle.setAttribute('aria-expanded', String(!panel.hidden));
      body.innerHTML = '';
      empty.hidden = routine.length > 0;
      ['AM', 'PM', 'Any time'].forEach(function (slot) {
        var items = routine.filter(function (r) { return r.slot === slot; });
        if (!items.length) return;
        var h = doc.createElement('p');
        h.className = 'v3-routine-step';
        h.textContent = slot;
        body.appendChild(h);
        var ul = doc.createElement('ul');
        ul.className = 'v3-routine-list';
        items.forEach(function (item) {
          var li = doc.createElement('li');
          var a = doc.createElement('a');
          a.href = item.href; a.textContent = item.name;
          var btn = doc.createElement('button');
          btn.type = 'button'; btn.className = 'v3-routine-remove'; btn.textContent = 'Remove';
          btn.setAttribute('aria-label', 'Remove ' + item.name + ' from my routine');
          btn.addEventListener('click', function () {
            routine = routine.filter(function (r) { return !(r.name === item.name && r.slot === item.slot); });
            save(ROUTINE_KEY, routine); render(); paintButtons();
          });
          li.append(a, btn);
          ul.appendChild(li);
        });
        body.appendChild(ul);
      });
      paintButtons();
    }

    var buttons = [];
    function paintButtons() {
      buttons.forEach(function (b) {
        var slot = b.select.value;
        var on = routine.some(function (r) { return r.name === b.name && r.slot === slot; });
        b.el.setAttribute('aria-pressed', String(on));
        b.el.textContent = on ? '✓ In my routine' : '+ Add to my routine';
      });
    }

    picks.forEach(function (h3) {
      var name = (h3.getAttribute('data-v3-routine-name') || h3.textContent).trim();
      var pick = h3.closest('.pick') || h3.parentNode;
      var wrap = doc.createElement('span');
      wrap.className = 'v3-routine-add';
      var button = doc.createElement('button');
      button.type = 'button';
      button.className = 'v3-routine-btn';
      button.setAttribute('aria-pressed', 'false');
      button.textContent = '+ Add to my routine';
      var select = doc.createElement('select');
      select.className = 'v3-routine-slot';
      select.setAttribute('aria-label', 'When to use ' + name);
      ['AM', 'PM', 'Any time'].forEach(function (s) {
        var o = doc.createElement('option'); o.value = s; o.textContent = s; select.appendChild(o);
      });
      select.style.cssText = 'margin-left:.35rem;padding:.3rem .4rem;border:1px solid #cfdcbe;border-radius:8px;font:inherit;font-size:.78rem;background:#fff';
      button.addEventListener('click', function () {
        var slot = select.value;
        var exists = routine.some(function (r) { return r.name === name && r.slot === slot; });
        if (exists) routine = routine.filter(function (r) { return !(r.name === name && r.slot === slot); });
        else routine.push({ name: name, slot: slot, href: location.pathname.split('/').pop() || 'index.html', page: pageTitle });
        save(ROUTINE_KEY, routine);
        render();
      });
      select.addEventListener('change', paintButtons);
      wrap.append(button, select);
      if (pick.tagName === 'DIV' && pick !== h3.parentNode) pick.appendChild(wrap);
      else if (h3.parentNode) h3.insertAdjacentElement('afterend', wrap);
      buttons.push({ el: button, name: name, select: select });
    });

    toggle.addEventListener('click', function () {
      panel.hidden = !panel.hidden;
      toggle.setAttribute('aria-expanded', String(!panel.hidden));
      if (!panel.hidden) panel.querySelector('button').focus();
    });
    dock.querySelector('[data-close]').addEventListener('click', function () {
      panel.hidden = true; toggle.setAttribute('aria-expanded', 'false'); toggle.focus();
    });
    dock.querySelector('.v3-routine-clear').addEventListener('click', function () {
      routine = []; save(ROUTINE_KEY, routine); render();
    });
    dock.querySelector('.v3-routine-copy').addEventListener('click', function () {
      var lines = ['My K-beauty routine'];
      ['AM', 'PM', 'Any time'].forEach(function (slot) {
        var items = routine.filter(function (r) { return r.slot === slot; });
        if (!items.length) return;
        lines.push('', slot + ':');
        items.forEach(function (i) { lines.push(' • ' + i.name); });
      });
      var text = lines.join('\n');
      var btn = this;
      function done() { btn.textContent = 'Copied'; setTimeout(function () { btn.textContent = 'Copy list for the store'; }, 1800); }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { fallback(text); });
      } else fallback(text);
      function fallback(t) {
        var ta = doc.createElement('textarea');
        ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
        doc.body.appendChild(ta); ta.select();
        try { doc.execCommand('copy'); done(); } catch (e) {}
        ta.remove();
      }
    });
    window.addEventListener('storage', function (e) {
      if (e.key !== ROUTINE_KEY) return;
      try { var v = JSON.parse(e.newValue || '[]'); routine = Array.isArray(v) ? v : []; } catch (err) { routine = []; }
      render();
    });
    render();
  }

  /* ---------------- homepage filter ---------------- */
  function initFilter() {
    var root = doc.getElementById('guides');
    if (!root) return;
    var grid = root.querySelector('.cards') || root.querySelector('.card-grid');
    if (!grid) return;
    var cards = [].slice.call(grid.querySelectorAll('.card'));
    if (!cards.length) return;

    var bar = doc.createElement('div');
    bar.className = 'v3-filterbar';
    bar.innerHTML =
      '<div class="v3-filterbar-row">' +
      '<label for="v3-search">Find a guide</label>' +
      '<input id="v3-search" type="search" placeholder="e.g. serum, sunscreen, tax refund" autocomplete="off">' +
      '<label class="v3-sr-only" for="v3-concern">Skin concern</label>' +
      '<select id="v3-concern"><option value="all">Any skin concern</option>' +
      '<option value="dry">Dry / dehydrated</option>' +
      '<option value="oily">Oily / blemish-prone</option>' +
      '<option value="sensitive">Sensitive / barrier</option>' +
      '<option value="dull">Dull / pigmentation</option></select>' +
      '<button type="button" class="v3-filter-toggle" aria-pressed="false">♡ Saved only</button>' +
      '<button type="button" class="v3-filter-clear" hidden>Clear</button>' +
      '</div><p class="v3-filter-status" role="status" aria-live="polite"></p>' +
      '<p class="v3-empty" hidden>No guide matches that filter yet. Try “serum”, “sunscreen” or clear the filter.</p>';
    var filters = root.querySelector('.category-filters');
    if (filters && filters.parentNode) filters.parentNode.insertBefore(bar, filters);

    var input = bar.querySelector('#v3-search');
    var concern = bar.querySelector('#v3-concern');
    var savedBtn = bar.querySelector('.v3-filter-toggle');
    var clearBtn = bar.querySelector('.v3-filter-clear');
    var statusEl = bar.querySelector('.v3-filter-status');
    var emptyEl = bar.querySelector('.v3-empty');
    var legacyCount = root.querySelector('#guide-filter-status');
    var savedOnly = false;

    var data = cards.map(function (card) {
      return {
        card: card,
        text: (card.textContent || '').toLowerCase(),
        concern: (card.dataset.v3Concern || card.dataset.guideConcern || '').toLowerCase(),
        href: (card.getAttribute('href') || '')
      };
    });

    function apply() {
      var q = input.value.trim().toLowerCase();
      var c = concern.value;
      var wishes = savedOnly ? store(WISH_KEY, []) : [];
      var wishHrefs = (Array.isArray(wishes) ? wishes : []).map(function (w) {
        return String(w.href || '').split('/').pop();
      });
      var shown = 0;
      data.forEach(function (d) {
        var ok = !q || d.text.indexOf(q) !== -1;
        if (ok && c !== 'all') ok = d.concern.split(' ').indexOf(c) !== -1;
        if (ok && savedOnly) ok = wishHrefs.indexOf(d.href.split('/').pop()) !== -1;
        if (ok) { d.card.removeAttribute('data-v3-hidden'); shown++; }
        else d.card.setAttribute('data-v3-hidden', '1');
      });
      var filtering = !!q || c !== 'all' || savedOnly;
      clearBtn.hidden = !filtering;
      emptyEl.hidden = shown !== 0;
      if (legacyCount) legacyCount.hidden = filtering;
      statusEl.textContent = filtering ? shown + ' of ' + data.length + ' guides match' : '';
    }
    input.addEventListener('input', apply);
    concern.addEventListener('change', apply);
    savedBtn.addEventListener('click', function () {
      savedOnly = !savedOnly;
      savedBtn.setAttribute('aria-pressed', String(savedOnly));
      apply();
    });
    clearBtn.addEventListener('click', function () {
      input.value = ''; concern.value = 'all'; savedOnly = false;
      savedBtn.setAttribute('aria-pressed', 'false'); apply(); input.focus();
    });
    root.addEventListener('click', function (e) {
      if (e.target.closest('[data-guide-filter]')) setTimeout(apply, 0);
    });
    window.addEventListener('storage', apply);
    apply();
  }

  function ready(fn) {
    if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', fn);
    else fn();
  }
  ready(function () {
    buildJumpNav();
    initChecklists();
    initRecent();
    initRoutine();
    initFilter();
  });
})();
