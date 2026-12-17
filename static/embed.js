// Loads the comparator only when asked, and only one copy at a time
const run = document.getElementById('run');
const box = document.getElementById('embed');
run.hidden = false;
run.addEventListener('click', () => {
  if (box.querySelector('iframe')) return;
  const frame = document.createElement('iframe');
  frame.src = run.dataset.src;
  frame.title = run.dataset.title;
  box.append(frame);
  box.hidden = false;
  run.hidden = true;
  frame.focus({ preventScroll: true });
  box.scrollIntoView({ block: 'start' });
});
document.getElementById('close').addEventListener('click', () => {
  box.querySelector('iframe').remove();
  box.hidden = true;
  run.hidden = false;
  run.focus();
});
