// Research page: interactive map of how the research topics connect.
// Without this script the same links stay available in the list below the map.
(function () {
  const box = document.getElementById('rmap-box');
  const dataEl = document.getElementById('rmap-data');
  const svg = document.getElementById('rmap-svg');
  if (!box || !dataEl || !svg) return;
  const D = JSON.parse(dataEl.textContent);
  const NS = 'http://www.w3.org/2000/svg';
  const BW = 164, BH = 62, CX = [94, 310, 526, 742];
  const card = document.getElementById('rmap-card');
  const ct = document.getElementById('rmap-ct'), cb = document.getElementById('rmap-cb'), cr = document.getElementById('rmap-cr');
  const narrow = () => matchMedia('(max-width: 760px)').matches;
  function el(name, attrs, parent) {
    const e = document.createElementNS(NS, name);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  const byId = {};
  D.n.forEach(n => { byId[n.id] = n; });
  const gHead = el('g', {}, svg), gEdge = el('g', {}, svg), gNode = el('g', {}, svg);
  D.columns.forEach((h, i) => {
    const t = el('text', { x: CX[i], y: 34, 'text-anchor': 'middle', class: 'rm-head' }, gHead);
    t.textContent = h;
  });
  const ctr = id => ({ x: CX[byId[id].col], y: byId[id].y, c: byId[id].col });
  function pathFor(a, b, ia, ib) {
    const A = ctr(ia), B = ctr(ib);
    if (A.c === B.c) {
      const dn = B.y > A.y;
      return 'M' + A.x + ',' + (A.y + (dn ? BH / 2 : -BH / 2)) + ' L' + B.x + ',' + (B.y + (dn ? -BH / 2 : BH / 2));
    }
    if (ia === 'S' && ib === 'I') {
      return 'M' + A.x + ',' + (A.y + BH / 2) + ' C' + A.x + ',438 834,438 834,330 L834,' + B.y + ' L' + (B.x + BW / 2) + ',' + B.y;
    }
    if (ia === 'T' && ib === 'I') {
      return 'M' + A.x + ',' + (A.y - BH / 2) + ' C' + A.x + ',52 ' + B.x + ',52 ' + B.x + ',' + (B.y - BH / 2);
    }
    const x1 = A.x + BW / 2, x2 = B.x - BW / 2, m = (x2 - x1) / 2;
    return 'M' + x1 + ',' + A.y + ' C' + (x1 + m) + ',' + A.y + ' ' + (x2 - m) + ',' + B.y + ' ' + x2 + ',' + B.y;
  }
  const edges = [], nodes = {};
  D.e.forEach((e, i) => {
    const g = el('g', {}, gEdge);
    const d = pathFor(byId[e.a], byId[e.b], e.a, e.b);
    const vis = el('path', { d, class: 'rm-line' }, g);
    const hit = el('path', {
      d, class: 'rm-hit', tabindex: 0, role: 'button',
      'aria-label': byId[e.a].t + ' and ' + byId[e.b].t + ': ' + e.text
    }, g);
    edges.push({ vis, hit, e });
    hit.addEventListener('pointerenter', ev => { if (ev.pointerType === 'mouse') open(i, ev); });
    hit.addEventListener('pointermove', ev => { if (ev.pointerType === 'mouse') place(ev.clientX, ev.clientY); });
    hit.addEventListener('pointerleave', ev => { if (ev.pointerType === 'mouse' && !pinned) close(); });
    hit.addEventListener('click', ev => { pinned = true; open(i, ev); place(ev.clientX, ev.clientY); });
    hit.addEventListener('keydown', ev => { if (ev.key === 'Escape') { pinned = false; close(); } });
    hit.addEventListener('focus', () => {
      const r = svg.getBoundingClientRect(), k = r.width / 840, p = hit.getPointAtLength(hit.getTotalLength() / 2);
      open(i, null); place(r.left + p.x * k, r.top + p.y * k);
    });
    hit.addEventListener('blur', () => { if (!pinned) close(); });
  });
  D.n.forEach(n => {
    const x = CX[n.col] - BW / 2, y = n.y - BH / 2, c = 9;
    const href = D.tix[n.topic] ? '#topic-' + D.tix[n.topic] : null;
    const g = el('g', {}, gNode);
    let host = g;
    if (href) { host = el('a', { href, 'aria-label': n.t + ': open its research topic' }, g); host.setAttribute('class', 'rm-link'); }
    const p = el('polygon', {
      points: [[x + c, y], [x + BW, y], [x + BW, y + BH - c], [x + BW - c, y + BH], [x, y + BH], [x, y + c]].join(' '),
      class: 'rm-node'
    }, host);
    const sub = n.s.split('|');
    const t0 = sub.length > 1 ? n.y - 11 : n.y - 5;
    el('text', { x: CX[n.col], y: t0, 'text-anchor': 'middle', class: 'rm-title' }, host).textContent = n.t;
    sub.forEach((line, k) => {
      el('text', { x: CX[n.col], y: t0 + 17 + k * 15, 'text-anchor': 'middle', class: 'rm-sub' }, host).textContent = line;
    });
    nodes[n.id] = p;
  });
  let pinned = false;
  function open(i, ev) {
    const o = edges[i], e = o.e;
    edges.forEach((q, j) => q.vis.classList.toggle('on', j === i));
    svg.classList.add('active');
    Object.keys(nodes).forEach(k => nodes[k].classList.toggle('on', k === e.a || k === e.b));
    ct.textContent = byId[e.a].t + ' \u2194 ' + byId[e.b].t;
    cb.textContent = e.text;
    cr.textContent = '';
    (e.refs || []).forEach((r, k) => {
      if (k) cr.appendChild(document.createTextNode(' \u00b7 '));
      const a = document.createElement('a');
      a.href = r.url; a.textContent = r.label;
      cr.appendChild(a);
    });
    card.hidden = false;
    card.classList.toggle('pinned', pinned);
    if (ev) place(ev.clientX, ev.clientY);
  }
  function close() {
    pinned = false;
    card.hidden = true;
    svg.classList.remove('active');
    edges.forEach(q => q.vis.classList.remove('on'));
    Object.keys(nodes).forEach(k => nodes[k].classList.remove('on'));
  }
  function place(cx, cy) {
    if (narrow()) { card.style.left = card.style.top = ''; return; }
    const r = box.getBoundingClientRect(), w = card.offsetWidth, h = card.offsetHeight;
    let x = cx - r.left + 16, y = cy - r.top + 16;
    if (x + w > r.width - 6) x = cx - r.left - w - 16;
    if (y + h > r.height - 6) y = cy - r.top - h - 16;
    card.style.left = Math.max(6, x) + 'px';
    card.style.top = Math.max(6, y) + 'px';
  }
  // A card that was opened by a click stays until the next click elsewhere or Escape.
  card.addEventListener('pointerleave', () => {});
  document.addEventListener('click', ev => { if (pinned && !ev.target.closest('.rm-hit') && !ev.target.closest('.rmap-card')) close(); });
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && pinned) close(); });
  box.hidden = false;
  box.classList.add('js');
})();
