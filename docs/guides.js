// video guides: one player, a list, prev / next, an address for every video (#zavdatok)
(function () {
  var $ = function (i) { return document.getElementById(i); }, v = $('vg-v'); if (!v) return;
  var rows = [].slice.call(document.querySelectorAll('.vg-row')), cur = 0, big = $('vg-big'), end = $('vg-end');
  var text = function (i) { return rows[i].querySelector('.vg-t').textContent; };
  function set(i, play, move) {
    cur = i; var r = rows[i], f = '/img/mebli/video/' + r.getAttribute('data-f');
    rows.forEach(function (x, k) { x.classList.toggle('on', k === i); if (k === i) x.setAttribute('aria-current', 'true'); else x.removeAttribute('aria-current'); });
    v.pause(); if (!play) v.controls = false; v.poster = f + '.jpg'; v.src = f + '.mp4'; end.hidden = true; big.hidden = !!play;
    var h = r.closest('.vg-g').querySelector('h2'); $('vg-sec').textContent = h.firstChild.textContent; $('vg-title').textContent = text(i);
    $('vg-n').textContent = (i + 1) + ' / ' + rows.length; $('vg-prev').disabled = i === 0; $('vg-fwd').disabled = i === rows.length - 1;
    $('vg-next').textContent = i < rows.length - 1 ? text(i + 1) : ''; $('vg-go').style.display = i < rows.length - 1 ? '' : 'none';
    if (move) {
      var t = $('vg-play').getBoundingClientRect(), top = 84;
      if (t.top < 0 || t.top > innerHeight * .4) scrollTo({ top: t.top + scrollY - top, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
      history.replaceState(null, '', '#' + r.getAttribute('data-a'));
    }
    if (play) go();
  }
  function go() { v.controls = true; big.hidden = true; end.hidden = true; var p = v.play(); if (p && p.catch) p.catch(function (e) { if (e.name !== 'AbortError') big.hidden = false; }); }
  rows.forEach(function (r, i) { r.addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); set(i, true, true); }); });
  big.addEventListener('click', go); v.addEventListener('play', function () { big.hidden = true; end.hidden = true; });
  v.addEventListener('ended', function () { if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen(); end.hidden = false; });
  $('vg-again').addEventListener('click', function () { v.currentTime = 0; go(); });
  $('vg-go').addEventListener('click', function () { set(cur + 1, true, true); });
  $('vg-prev').addEventListener('click', function () { set(cur - 1, true, true); });
  $('vg-fwd').addEventListener('click', function () { set(cur + 1, true, true); });
  function fromHash(move) { var a = location.hash.slice(1); for (var i = 0; i < rows.length; i++) if (rows[i].getAttribute('data-a') === a) { set(i, false, move); return true; } return false; }
  addEventListener('hashchange', function () { fromHash(true); });
  v.addEventListener('click', function () { if (!v.controls) go(); });
  if (!fromHash(false)) set(0, false, false);
})();
