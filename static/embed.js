// Loads the comparator only when asked, so the page itself stays fast
const run = document.getElementById('run');
run.hidden = false;
run.addEventListener('click', () => {
  const frame = document.createElement('iframe');
  frame.src = run.dataset.src;
  frame.title = run.dataset.title;
  document.getElementById('embed').append(frame);
  run.hidden = true;
  frame.focus();
  frame.scrollIntoView({ block: 'start' });
});
