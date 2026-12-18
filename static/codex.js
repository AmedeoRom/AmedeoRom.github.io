// Research page: show one topic at a time. Without this script every topic stays visible.
(function () {
  const box = document.getElementById('codex');
  if (!box) return;
  const entries = Array.from(box.querySelectorAll('.entry'));
  const links = Array.from(box.querySelectorAll('.codex-index a'));
  function show(id, move) {
    if (!entries.some(e => e.id === id)) id = entries[0].id;
    entries.forEach(e => e.classList.toggle('on', e.id === id));
    links.forEach(a => {
      if (a.getAttribute('href') === '#' + id) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
    if (move) {
      const e = document.getElementById(id);
      if (e.getBoundingClientRect().top < 0 || matchMedia('(max-width: 760px)').matches) e.scrollIntoView({ block: 'start' });
    }
  }
  box.classList.add('codex-js');
  links.forEach(a => a.addEventListener('click', ev => {
    ev.preventDefault();
    const id = a.getAttribute('href').slice(1);
    try { history.replaceState(null, '', '#' + id); } catch (e) {}
    show(id, true);
  }));
  window.addEventListener('hashchange', () => show(location.hash.slice(1), true));
  show(location.hash.slice(1), false);
})();
