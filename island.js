(() => {
  const $ = selector => document.querySelector(selector);
  const toggle = $('#toggle');
  const setMenu = open => toggle.setAttribute('aria-expanded', String(open));
  toggle.addEventListener('click', () => setMenu(toggle.getAttribute('aria-expanded') !== 'true'));
  document.addEventListener('click', e => {
    if (!toggle.contains(e.target)) setMenu(false);
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
      setMenu(false);
      toggle.focus();
    }
  });

  const split = $('.split');
  const wipe = $('#wipe');
  function update() {
    split.style.setProperty('--level', wipe.value + '%');
    wipe.setAttribute('aria-valuetext', wipe.value + '% original');
    $('.old').style.visibility = wipe.value < 13 ? 'hidden' : 'visible';
    $('.new').style.visibility = wipe.value > 78 ? 'hidden' : 'visible';
  }
  wipe.addEventListener('input', update);
  const spots = [...document.querySelectorAll('#spots button')];
  let loading = 0;
  spots.forEach(button => button.addEventListener('click', async () => {
    const id = ++loading;
    const name = button.dataset.spot;
    const assets = ['before', 'after'].map(side => {
      const i = new Image();
      i.src = 'assets/' + name + '-' + side + '.webp' + (name === 'garage' && side === 'after' ? '?v=011' : '');
      return i;
    });
    split.setAttribute('aria-busy','true');
    try {
      await Promise.all(assets.map(i => i.decode()));
      if (id !== loading) return;
      $('#before').src = assets[0].src;
      $('#after').src = assets[1].src;
      $('#before').alt = button.textContent + ' in the original game';
      $('#after').alt = name === 'garage'
        ? 'Garage with the red dune buggy behind glass and its silver miniature above the door'
        : button.textContent + ' in RE-BRICKED';
      spots.forEach(b => b.setAttribute('aria-pressed', String(button === b)));
    } catch {
      if (id === loading) window.location.assign(assets[1].src);
    } finally {
      if (id === loading) split.removeAttribute('aria-busy');
    }
  }));

  // Link directly to a location without changing the normal landing view.
  const initial = spots.find(b => b.dataset.spot === location.hash.slice(1));
  if (initial) {
    initial.click();
    $('#compare').scrollIntoView({behavior: 'instant'});
  }

  const viewer = $('#viewer');
  const large = $('#large');
  const caption = $('#caption');
  const reel = $('.tv video');
  const film = $('#film');
  const pause = $('#pause');
  const gallery = [...document.querySelectorAll('.gallery a')];
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  let index = 0;
  let visible = false;
  let allowed = !reduced.matches;
  function refreshVideo() {
    if (!allowed || !visible || viewer.open || document.hidden) reel.pause();
    else reel.play().catch(() => {});
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(entries => {
      visible = entries[0].isIntersecting;
      refreshVideo();
    }, {threshold: .1}).observe(reel);
  } else visible = true;
  document.addEventListener('visibilitychange', refreshVideo);
  function drawPause() {
    pause.setAttribute('aria-label', (reel.paused ? 'Play' : 'Pause') + ' gameplay reel');
    pause.innerHTML = reel.paused
      ? '<svg class="i" aria-hidden="true"><use href="#playIcon"/></svg>'
      : '<svg class="i" aria-hidden="true" viewBox="0 0 24 24"><path d="M8 4v16m8 0V4" stroke-width="5"/></svg>';
  }
  reel.addEventListener('play', drawPause);
  reel.addEventListener('pause', drawPause);
  pause.addEventListener('click', () => {
    allowed = reel.paused;
    refreshVideo();
  });

  if (!viewer.showModal) return;
  function showImage(n) {
    index = (n + gallery.length) % gallery.length;
    large.src = gallery[index].href;
    large.alt = gallery[index].querySelector('img').alt;
    caption.textContent = large.alt + '  ·  ' + (index + 1) + ' / ' + gallery.length;
  }
  function showViewer(video) {
    film.hidden = !video;
    large.hidden = video;
    $('#prev').hidden = $('#nextPic').hidden = video;
    viewer.showModal();
    refreshVideo();
  }
  gallery.forEach((a,n) => a.addEventListener('click', e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    showImage(n);
    showViewer(false);
  }));
  $('#prev').onclick = () => showImage(index - 1);
  $('#nextPic').onclick = () => showImage(index + 1);
  viewer.addEventListener('keydown', e => {
    if (large.hidden) return;
    if (e.key === 'ArrowRight') showImage(index + 1);
    if (e.key === 'ArrowLeft') showImage(index - 1);
  });
  $('#dismiss').onclick = () => viewer.close();
  viewer.addEventListener('click', e => { if (e.target === viewer) viewer.close(); });
  viewer.addEventListener('close', () => {
    film.pause();
    refreshVideo();
  });
  [$('#watch'), $('#expand')].forEach(a => a.addEventListener('click', e => {
    if (e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;
    e.preventDefault();
    caption.textContent = 'Island tour  ·  30 seconds of silent gameplay';
    showViewer(true);
    if (!film.src) film.src = a.href;
    film.currentTime = a === $('#expand') ? reel.currentTime : 0;
    film.play().catch(() => {});
  }));
})();
