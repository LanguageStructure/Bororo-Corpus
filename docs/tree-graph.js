/* Desenho das árvores de dependências, comum a todo o site.
   CorBoTree.svg(tokens) devolve o SVG; tokens = [{id, form, lemma, upos, head, deprel}].
   Cada arco sobe um nível acima dos arcos que contém ou cruza, para os rótulos não se sobreporem.
   Ao passar o mouse numa palavra, ficam em destaque só os arcos dela. */
window.CorBoTree = (() => {
  'use strict';
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const EN = document.documentElement.lang.startsWith('en');
  const TEXT = '"Gentium Book Plus","Charis SIL",Georgia,serif', UI = '"Alegreya Sans",system-ui,sans-serif';
  const pen = document.createElement('canvas').getContext('2d');
  const width = (t, font) => { pen.font = font; return pen.measureText(t).width; };
  const ready = document.fonts ? Promise.all(['19px', '700 19px', 'italic 14px'].map(f => document.fonts.load(`${f} "Gentium Book Plus"`))
    .concat(document.fonts.load('13px "Alegreya Sans"'))).catch(() => {}) : Promise.resolve();
  const STEP = 25;

  function svg(tokens) {
    let x = 8;
    const w = tokens.map(t => ({id: Number(t.id), form: String(t.form ?? ''), lemma: t.lemma && t.lemma !== '_' && t.upos !== 'PUNCT' ? t.lemma : '',
      pos: t.upos && t.upos !== '_' && t.upos !== 'PUNCT' ? t.upos : '', head: Number(t.head), rel: String(t.deprel || '')}));
    const at = new Map(w.map(t => [t.id, t]));
    for (const t of w) {
      t.w = Math.max(width(t.form, `700 19px ${TEXT}`), width(t.lemma, `italic 14.5px ${TEXT}`), width(t.pos, `13px ${UI}`) + 6, width(t.rel, `13.5px ${UI}`) + 10);
      t.x = x + t.w / 2; x += t.w + 20;
    }
    const W = Math.ceil(x - 12);
    const arcs = w.filter(t => t.head > 0 && t.head !== t.id && at.has(t.head)).map(t => ({t, h: at.get(t.head), a: Math.min(t.id, t.head), b: Math.max(t.id, t.head)}))
      .sort((p, q) => p.b - p.a - (q.b - q.a));
    arcs.forEach((p, i) => { p.y = 1 + Math.max(0, ...arcs.slice(0, i).filter(q => q.a < p.b && p.a < q.b).map(q => q.y)); });
    const top = 20 + STEP * Math.max(1, ...arcs.map(p => p.y)), base = top + 6, H = base + 60;
    // As pontas que saem da mesma palavra para o mesmo lado se abrem em leque: arco mais longo, mais perto do centro.
    const edges = arcs.map(({t, h, y}) => {
      const dir = Math.sign(t.x - h.x), out = arcs.filter(q => q.h === h && Math.sign(q.t.x - h.x) === dir).sort((p, q) => q.y - p.y);
      const k = out.findIndex(q => q.t === t), room = Math.max(4, h.w / 2 - 6), gap = Math.min(5, room / (out.length + 1));
      const x1 = h.x + dir * (7 + k * gap), x2 = t.x - dir * 2, yy = top - y * STEP, r = Math.min(9, Math.abs(x2 - x1) / 2);
      const d = `data-h="${h.id}" data-d="${t.id}"`;
      return [`<g class="dep-edge" ${d}><path class="dep-arc" d="M${x1.toFixed(1)} ${top}V${yy + r}Q${x1.toFixed(1)} ${yy} ${(x1 + dir * r).toFixed(1)} ${yy}H${(x2 - dir * r).toFixed(1)}Q${x2.toFixed(1)} ${yy} ${x2.toFixed(1)} ${yy + r}V${top - 5}"/><path class="dep-tip" d="M${(x2 - 4).toFixed(1)} ${top - 7}h8l-4 8z"/></g>`,
        `<g class="dep-edge" ${d}><text class="dep-rel" x="${((x1 + x2) / 2).toFixed(1)}" y="${yy - 4}" text-anchor="middle">${esc(t.rel)}</text></g>`];
    });
    const words = w.map(t => {
      const fw = width(t.form, `700 19px ${TEXT}`) + 14, X = t.x.toFixed(1);
      return `<g class="dep-word" data-i="${t.id}">${t.head === 0 ? `<rect class="dep-plate" x="${(t.x - fw / 2).toFixed(1)}" y="${base}" width="${fw.toFixed(1)}" height="25" rx="4"/>` : ''}` +
        `<text class="dep-form${t.head === 0 ? ' dep-root' : ''}" lang="bor" x="${X}" y="${base + 18}" text-anchor="middle">${esc(t.form)}</text>` +
        `<text class="dep-lemma" lang="bor" x="${X}" y="${base + 38}" text-anchor="middle">${esc(t.lemma)}</text><text class="dep-pos" x="${X}" y="${base + 54}" text-anchor="middle">${esc(t.pos)}</text></g>`;
    }).join('');
    return `<svg class="dep-svg" xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${EN ? 'Dependency tree' : 'Árvore de dependências'}">${edges.map(e => e[0]).join('')}${edges.map(e => e[1]).join('')}${words}</svg>`;
  }

  // SVG autônomo, com as cores gravadas, para artigos e slides.
  const STYLE = `.dep-form{font:19px ${TEXT};fill:#14213a}.dep-root{font-weight:700}.dep-plate{fill:#f6b31c}.dep-lemma{font:italic 14.5px ${TEXT};fill:#55617a}.dep-pos{font:13px ${UI};fill:#55617a}.dep-rel{font:13.5px ${UI};fill:#084a83;stroke:#fff;stroke-width:4px;paint-order:stroke}.dep-arc{fill:none;stroke:#0b5fa5;stroke-width:1.5}.dep-tip{fill:#0b5fa5}`;
  function download(el, name) {
    const c = el.cloneNode(true);
    c.classList.remove('on');
    c.querySelectorAll('.lit').forEach(e => e.classList.remove('lit'));
    const s = document.createElementNS('http://www.w3.org/2000/svg', 'style');
    s.textContent = STYLE;
    const bg = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    for (const [k, v] of [['width', '100%'], ['height', '100%'], ['fill', '#fff']]) bg.setAttribute(k, v);
    c.prepend(s, bg);
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob(['<?xml version="1.0" encoding="UTF-8"?>\n', new XMLSerializer().serializeToString(c)], {type: 'image/svg+xml'}));
    a.download = `corbo-${String(name || 'arvore').replace(/[^\w.-]+/g, '_')}.svg`;
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  document.addEventListener('pointerover', e => {
    const g = e.target.closest?.('.dep-word'), s = e.target.closest?.('.dep-svg');
    document.querySelectorAll('.dep-svg.on').forEach(o => { if (o !== s || !g) o.classList.remove('on'); });
    if (!g) return;
    s.classList.add('on');
    s.querySelectorAll('.dep-edge').forEach(p => p.classList.toggle('lit', p.dataset.h === g.dataset.i || p.dataset.d === g.dataset.i));
  });
  return {svg, download, ready};
})();
