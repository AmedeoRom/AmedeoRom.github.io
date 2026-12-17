// Pop-ups open on hover and keyboard focus through CSS alone. This adds tapping and Escape.
const nodes = document.querySelectorAll('.node');
nodes.forEach(node => {
  const button = node.querySelector('button');
  button.addEventListener('click', () => { node.classList.remove('dismissed'); node.classList.add('open'); button.focus(); });
  ['mouseenter', 'mouseleave', 'focusin'].forEach(type => node.addEventListener(type, () => node.classList.remove('dismissed')));
  node.addEventListener('focusout', () => node.classList.remove('open', 'dismissed'));
});
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  nodes.forEach(node => { node.classList.remove('open'); node.classList.add('dismissed'); });
});
