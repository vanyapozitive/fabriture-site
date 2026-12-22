/* Fabriture site behaviour: burger menu, random home circles, works album, reveal on scroll. */
(function () {
  var d = document;
  // burger
  var hdr = d.querySelector('header');
  if (hdr) {
    var b = d.createElement('button');
    b.className = 'burger'; b.type = 'button'; b.setAttribute('aria-label', d.documentElement.lang === 'uk' ? 'Меню' : 'Menu'); b.setAttribute('aria-expanded', 'false');
    b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';
    hdr.appendChild(b);
    b.addEventListener('click', function () { var o = hdr.classList.toggle('open'); b.setAttribute('aria-expanded', o ? 'true' : 'false'); });
    hdr.querySelectorAll('nav a').forEach(function (a) { a.addEventListener('click', function () { hdr.classList.remove('open'); }); });
  }
  // home: 5 random works from the featured pool
  if (window.FAB_POOL) {
    var p = window.FAB_POOL.slice();
    for (var i = p.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = p[i]; p[i] = p[j]; p[j] = t; }
    d.querySelectorAll('[data-pick]').forEach(function (a, k) {
      var w = p[k]; if (!w) return;
      a.href = a.getAttribute('href').split('#')[0] + '#' + w.id; var im = a.querySelector('img'); im.src = w.img; im.alt = w.t;
    });
  }
  // works page album
  var W = window.FAB_WORKS, dlg = d.getElementById('album');
  if (W && dlg) {
    var q = function (n) { return dlg.querySelector('[data-a="' + n + '"]'); };
    var cur = null, idx = 0, pushed = false, tpl = q('thumb'), thumbs = q('thumbs'), lastFocus = null;
    function draw() {
      var w = W[cur], n = w.f.length; idx = (idx + n) % n;
      q('title').textContent = w.t; q('place').textContent = w.types; q('counter').textContent = (idx + 1) + ' / ' + n;
      var im = q('img'); im.src = w.f[idx]; im.alt = w.t;
      [q('prev'), q('next')].forEach(function (x) { if (x) x.style.visibility = n > 1 ? 'visible' : 'hidden'; });
      thumbs.querySelectorAll('button').forEach(function (x) { x.remove(); });
      w.f.forEach(function (f, k) {
        var c = tpl.content.firstElementChild.cloneNode(true), ti = c.querySelector('img');
        ti.src = f.replace('.jpg', '-s.jpg');
        ti.style.border = '2px solid ' + (k === idx ? '#FFFFFF' : 'transparent'); ti.style.opacity = k === idx ? '1' : '0.6';
        c.addEventListener('click', function () { idx = k; draw(); });
        thumbs.appendChild(c);
      });
    }
    function open(id, push) {
      if (!W[id]) return; cur = id; idx = 0; lastFocus = d.activeElement; pushed = push !== false;
      dlg.hidden = false; d.body.classList.add('noscroll'); draw();
      if (pushed) history.pushState({ album: id }, '', '#' + id);   // the phone's «back» closes the album, not the page
      var c = q('close'); if (c) c.focus();
    }
    function close(back) {
      if (dlg.hidden) return;
      dlg.hidden = true; d.body.classList.remove('noscroll'); cur = null;
      if (pushed && !back) history.back(); else if (!back) history.replaceState(null, '', location.pathname + location.search);
      pushed = false;
      if (lastFocus) lastFocus.focus();
    }
    d.querySelectorAll('[data-open]').forEach(function (x) { x.addEventListener('click', function () { open(x.getAttribute('data-open')); }); });
    q('close').addEventListener('click', function () { close(); });
    addEventListener('popstate', function () { if (!fromHash()) close(true); });
    if (q('prev')) q('prev').addEventListener('click', function () { idx--; draw(); });
    if (q('next')) q('next').addEventListener('click', function () { idx++; draw(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    d.addEventListener('keydown', function (e) {
      if (dlg.hidden) return;
      if (e.key === 'Escape') close(); else if (e.key === 'ArrowLeft') { idx--; draw(); } else if (e.key === 'ArrowRight') { idx++; draw(); }
    });
    var sx = null;
    dlg.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    dlg.addEventListener('touchend', function (e) { if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) { idx += dx < 0 ? 1 : -1; draw(); } sx = null; });
    var more = d.getElementById('show-all');
    if (more) more.addEventListener('click', function () { d.querySelectorAll('.more-item').forEach(function (x) { x.hidden = false; }); more.parentNode.remove(); });
    function fromHash() { var h = location.hash.slice(1); if (!h || !W[h]) return false;  var el = d.querySelector('[data-open="' + h + '"]'); if (el && el.hidden) { more && more.click(); } open(h, false); return true; }
    fromHash();
  }
  // MebliBook show: arrows, keyboard, swipe (the browser's own scroll)
  var show = d.querySelector('.mb-show');
  if (show) {
    var bs = d.querySelectorAll('[data-show]'), nav = d.querySelectorAll('.mb-nav [data-show]'), n = show.children.length;
    var at = function () { return Math.round(show.scrollLeft / show.clientWidth); };
    var paint = function () { var i = at(); nav[0].disabled = i <= 0; nav[1].disabled = i >= n - 1; };
    var want = null, tm, go = function (s) { want = Math.max(0, Math.min(n - 1, (want === null ? at() : want) + s)); clearTimeout(tm); tm = setTimeout(function () { want = null; }, 700);
      show.scrollTo({ left: want * show.clientWidth, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); };
    bs.forEach(function (b) { b.addEventListener('click', function () { go(+b.getAttribute('data-show')); }); });
    show.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); go(e.key === 'ArrowRight' ? 1 : -1); } });
    show.addEventListener('scroll', paint, { passive: true }); paint();
  }
  // reveal on scroll
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    d.querySelectorAll('section').forEach(function (s, k) {
      if (k === 0) return;
      var r = s.getBoundingClientRect(); if (r.top < innerHeight) return;
      s.classList.add('rv'); io.observe(s);
    });
  }
})();
