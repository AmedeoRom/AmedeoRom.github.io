// Teaching page: numbers count up when the counters come into view. Without this script the final numbers are shown.
(function () {
  const box = document.querySelector('.counters');
  if (!box || matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const nums = Array.from(box.querySelectorAll('.n'));
  box.classList.add('pre');
  nums.forEach(n => { n.textContent = '0'; });
  const io = new IntersectionObserver(entries => {
    if (!entries.some(e => e.isIntersecting)) return;
    io.disconnect();
    box.classList.remove('pre');
    const t0 = performance.now(), D = 1100;
    (function tick(now) {
      const k = Math.min(1, (now - t0) / D), e = 1 - Math.pow(1 - k, 3);
      nums.forEach(n => { n.textContent = Math.round(e * +n.dataset.n); });
      if (k < 1) requestAnimationFrame(tick);
    })(t0);
  }, { threshold: 0.4 });
  io.observe(box);
})();
