// Opening screen on the home page. Skippable, shown at most once every 30 minutes; index.html?intro replays it.
(function () {
  const root = document.documentElement;
  const box = document.getElementById('intro');
  if (!box || !root.classList.contains('intro')) return;
  const parts = Array.from(document.querySelectorAll('body > header, body > main, body > footer'));
  parts.forEach(p => p.setAttribute('inert', ''));
  let done = false;
  const timers = [];
  function later(fn, ms) { timers.push(setTimeout(fn, ms)); }
  function finish() {
    if (done) return;
    done = true;
    timers.forEach(clearTimeout);
    try { localStorage.setItem('intro-ts', String(Date.now())); } catch (e) {}
    parts.forEach(p => p.removeAttribute('inert'));
    box.classList.add('leave');
    setTimeout(() => root.classList.remove('intro'), 650);
  }
  box.addEventListener('click', finish);
  document.addEventListener('keydown', finish, { once: true });
  document.addEventListener('touchstart', finish, { once: true, passive: true });

  // Type the lines one after the other
  const list = box.querySelector('.intro-lines');
  const lines = JSON.parse(list.dataset.lines);
  lines.forEach((text, i) => {
    const li = document.createElement('li');
    list.appendChild(li);
    const start = 200 + i * 550;
    const step = Math.max(8, Math.min(28, 500 / text.length));
    for (let k = 1; k <= text.length; k++) later(() => { li.textContent = '> ' + text.slice(0, k); }, start + k * step);
  });
  later(() => box.classList.add('show'), 2400);
  later(finish, 5000);
})();
