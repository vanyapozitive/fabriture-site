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
  // © years: the range grows by itself
  d.querySelectorAll('[data-year]').forEach(function (x) { var a = +x.getAttribute('data-year'), n = new Date().getFullYear(); if (n > a) x.textContent = a + '–' + n; });
  // home: random works from the featured pool (6 on a phone, 5 elsewhere)
  if (window.FAB_POOL) {
    var p = window.FAB_POOL.slice();
    for (var i = p.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = p[i]; p[i] = p[j]; p[j] = t; }
    d.querySelectorAll('[data-pick]').forEach(function (a, k) {
      var w = p[k]; if (!w) return;
      a.href = a.getAttribute('href').split('#')[0] + '#' + w.id; var im = a.querySelector('img'); im.src = w.img; im.alt = w.t;
    });
  }
  // photo viewer: works page and service pages
  var W = window.FAB_WORKS, dlg = d.getElementById('album');
  if (W && dlg) {
    var q = function (n) { return dlg.querySelector('[data-a="' + n + '"]'); };
    var cur = null, idx = 0, pushed = false, tpl = q('thumb'), thumbs = q('thumbs'), stage = q('stage'), img = q('img'), lastFocus = null;
    var z = 1, x0 = 0, y0 = 0, base = null;                       // zoom and shift of the photo; its unzoomed place on the stage
    function show() { img.style.transform = z > 1 ? 'translate(' + x0 + 'px,' + y0 + 'px) scale(' + z + ')' : ''; stage.classList.toggle('zoomed', z > 1); }
    function reset() { z = 1; x0 = y0 = 0; base = null; show(); }
    function place() { if (!base) { var s = stage.getBoundingClientRect(), r = img.getBoundingClientRect(); base = { l: r.left - s.left, t: r.top - s.top, w: r.width, h: r.height, W: s.width, H: s.height, sl: s.left, st: s.top }; } return base; }
    function limit() {                                            // no empty gap while the zoomed photo is larger than the stage
      var b = place(), fit = function (v, off, size, full) { size *= z; return size <= full ? (full - size) / 2 - off : Math.min(-off, Math.max(full - size - off, v)); };
      x0 = fit(x0, b.l, b.w, b.W); y0 = fit(y0, b.t, b.h, b.H);
    }
    function zoomTo(k, cx, cy) {                                  // keeps the point under the fingers or the cursor in place
      var b = place(), px = cx - b.sl - b.l, py = cy - b.st - b.t; k = Math.min(5, Math.max(1, k));
      x0 = px - (px - x0) * k / z; y0 = py - (py - y0) * k / z; z = k; if (z <= 1.02) { reset(); return; } limit(); show();
    }
    function draw() {
      var w = W[cur], n = w.f.length; idx = (idx + n) % n; reset();
      q('title').textContent = w.t; q('counter').textContent = (idx + 1) + ' / ' + n;
      img.src = w.f[idx]; img.alt = w.t;
      [q('prev'), q('next')].forEach(function (x) { x.style.display = n > 1 ? '' : 'none'; });
      thumbs.querySelectorAll('button').forEach(function (x, k) { if (k === idx) { x.setAttribute('aria-current', 'true'); thumbs.scrollLeft = x.offsetLeft - (thumbs.clientWidth - x.offsetWidth) / 2; } else x.removeAttribute('aria-current'); });
      if (n > 1) [1, n - 1].forEach(function (s) { new Image().src = w.f[(idx + s) % n]; });
    }
    function open(id, push, at) {
      if (!W[id]) return; cur = id; idx = at || 0; lastFocus = d.activeElement; pushed = push !== false;
      thumbs.querySelectorAll('button').forEach(function (x) { x.remove(); });
      if (W[id].f.length > 1) W[id].f.forEach(function (f, k) {
        var c = tpl.content.firstElementChild.cloneNode(true); c.querySelector('img').src = f.replace('.jpg', '-s.jpg');
        c.addEventListener('click', function () { idx = k; draw(); }); thumbs.appendChild(c);
      });
      dlg.hidden = false; d.body.classList.add('noscroll'); draw();
      if (pushed) history.pushState({ album: id }, '', '#' + id);   // the phone's «back» closes the album, not the page
      q('close').focus();
    }
    function close(back) {
      if (dlg.hidden) return;
      dlg.hidden = true; d.body.classList.remove('noscroll'); cur = null; reset();
      if (pushed && !back) history.back(); else if (!back) history.replaceState(null, '', location.pathname + location.search);
      pushed = false;
      if (lastFocus) lastFocus.focus();
    }
    function step(s) { idx += s; draw(); }
    d.querySelectorAll('[data-open]').forEach(function (x) { x.addEventListener('click', function () { open(x.getAttribute('data-open'), true, +x.getAttribute('data-at') || 0); }); });
    q('close').addEventListener('click', function () { close(); });
    q('prev').addEventListener('click', function () { step(-1); }); q('next').addEventListener('click', function () { step(1); });
    addEventListener('popstate', function () { if (!fromHash()) close(true); });
    addEventListener('resize', function () { if (!dlg.hidden) reset(); });
    d.addEventListener('keydown', function (e) {
      if (dlg.hidden) return;
      if (e.key === 'Escape') close(); else if (e.key === 'ArrowLeft') step(-1); else if (e.key === 'ArrowRight') step(1);
      else if (e.key === 'Tab') {                                 // the focus stays inside the viewer
        var a = [].filter.call(dlg.querySelectorAll('button'), function (x) { return x.offsetParent; }), i = a.indexOf(d.activeElement);
        if (e.shiftKey ? i <= 0 : i === a.length - 1) { e.preventDefault(); a[e.shiftKey ? a.length - 1 : 0].focus(); }
      }
    });
    // fingers and mouse: two fingers zoom, one moves the zoomed photo or swipes to the next one, a tap beside the photo closes
    var P = {}, start = null, two = null, lastTap = 0;
    var pts = function () { return Object.keys(P).map(function (k) { return P[k]; }); };
    var span = function (a) { return { d: Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) || 1, x: (a[0].x + a[1].x) / 2, y: (a[0].y + a[1].y) / 2 }; };
    stage.addEventListener('pointerdown', function (e) {
      if (e.target.closest('button') || e.button > 0) return;
      try { stage.setPointerCapture(e.pointerId); } catch (_) {}
      P[e.pointerId] = { x: e.clientX, y: e.clientY }; var a = pts();
      if (a.length === 1) start = { x: e.clientX, y: e.clientY, x0: x0, y0: y0, on: e.target === img, moved: false, pinch: false, mouse: e.pointerType === 'mouse' };
      if (a.length === 2) { if (start) start.pinch = true; two = span(a); }
    });
    stage.addEventListener('pointermove', function (e) {
      if (!P[e.pointerId]) return; P[e.pointerId] = { x: e.clientX, y: e.clientY }; var a = pts();
      if (a.length === 2 && two) { var n = span(a); x0 += n.x - two.x; y0 += n.y - two.y; zoomTo(z * n.d / two.d, n.x, n.y); two = n; return; }
      if (!start || start.pinch) return;
      if (Math.hypot(e.clientX - start.x, e.clientY - start.y) > 8) start.moved = true;
      if (z > 1 && start.moved) { x0 = start.x0 + e.clientX - start.x; y0 = start.y0 + e.clientY - start.y; limit(); show(); }
    });
    var up = function (e) {
      if (!P[e.pointerId]) return; delete P[e.pointerId]; two = null;
      if (Object.keys(P).length || !start) return;
      var s = start, dx = e.clientX - s.x, dy = e.clientY - s.y; start = null;
      if (e.type === 'pointercancel' || s.pinch) return;          // after a pinch the photo stays, it never turns the page
      if (s.moved) { if (z === 1 && !s.mouse && Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) && W[cur].f.length > 1) step(dx < 0 ? 1 : -1); return; }
      if (!s.on) { close(); return; }
      var now = Date.now();
      if (s.mouse) zoomTo(z > 1 ? 1 : 2.5, e.clientX, e.clientY);
      else if (now - lastTap < 320) { lastTap = 0; zoomTo(z > 1 ? 1 : 2.5, e.clientX, e.clientY); } else lastTap = now;
    };
    stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
    stage.addEventListener('wheel', function (e) { e.preventDefault(); if (e.ctrlKey || !e.deltaX) zoomTo(z * Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .002)), e.clientX, e.clientY); }, { passive: false });
    ['gesturestart', 'gesturechange'].forEach(function (g) { dlg.addEventListener(g, function (e) { e.preventDefault(); }); });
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
