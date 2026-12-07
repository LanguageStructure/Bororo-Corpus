/* Funções comuns do módulo de aprendizagem (exercícios, vocabulário, lições).
   Dados: data/aprendizagem-*.json, gerados por scripts/build_learning_data.py.
   O progresso fica só neste navegador (localStorage); se o armazenamento não
   estiver disponível, tudo funciona sem salvar. */
(() => {
  'use strict';
  const KEY = 'corbo-aprendizagem-v1';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const pick = a => a[Math.floor(Math.random() * a.length)];

  let state = {};
  try { state = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { state = {}; }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* sem armazenamento */ } };
  const get = (k, d) => (k in state ? state[k] : d);
  const set = (k, v) => { state[k] = v; save(); };

  // Terminologia: 'escolar' (português) ou 'ud' (etiquetas do CoNLL-U).
  const UPOS = {
    ADJ: 'adjetivo', ADP: 'posposição', ADV: 'advérbio', AUX: 'auxiliar', CCONJ: 'conjunção coordenativa',
    DET: 'determinante', INTJ: 'interjeição', NOUN: 'substantivo', NUM: 'numeral', PART: 'partícula',
    PRON: 'pronome', PROPN: 'nome próprio', PUNCT: 'pontuação', SCONJ: 'conjunção subordinativa',
    SYM: 'símbolo', VERB: 'verbo', X: 'outra classe'
  };
  const PERSON = {
    '1sg': ['1ª pessoa do singular (eu)', 'Person=1 Number=Sing'],
    '2sg': ['2ª pessoa do singular (você)', 'Person=2 Number=Sing'],
    '3sg': ['3ª pessoa do singular (ele, ela)', 'Person=3 Number=Sing'],
    '1pl.in': ['1ª do plural inclusiva (nós, com você)', 'Person=1 Number=Plur Clusivity=In'],
    '1pl.ex': ['1ª do plural exclusiva (nós, sem você)', 'Person=1 Number=Plur Clusivity=Ex'],
    '1pl': ['1ª pessoa do plural (nós)', 'Person=1 Number=Plur'],
    '2pl': ['2ª pessoa do plural (vocês)', 'Person=2 Number=Plur'],
    '3pl': ['3ª pessoa do plural (eles, elas)', 'Person=3 Number=Plur']
  };
  // Classes do dicionário público (códigos da planilha). Rótulos a confirmar por FFG.
  const DICT_POS = {
    S: 'substantivo', V: 'verbo', VT: 'verbo transitivo', VC: 'verbo causativo', PPASS: 'particípio passivo',
    PPAS: 'particípio passivo', PPART: 'particípio', ADV: 'advérbio', POSP: 'posposição', SUF: 'sufixo',
    IP: 'índice pessoal', PRON: 'pronome', DEM: 'demonstrativo', NUM: 'numeral', CONJ: 'conjunção',
    INTJ: 'interjeição', PRCL: 'partícula', PROPN: 'nome próprio', LEX: 'entrada lexical', '': 'sem classe'
  };
  const term = () => get('terminologia', 'escolar');
  const upos = u => term() === 'ud' ? u : (UPOS[u] || u);
  const person = k => (PERSON[k] || [k, k])[term() === 'ud' ? 1 : 0];
  const dictPos = p => term() === 'ud' ? (p || '—') : (DICT_POS[p] ?? p);

  function personKey(feats) {
    const f = Object.fromEntries(String(feats || '').split('|').filter(x => x.includes('=')).map(x => x.split('=')));
    if (!['1', '2', '3'].includes(f.Person) || !['Sing', 'Plur'].includes(f.Number)) return null;
    if (f.Number === 'Sing') return f.Person + 'sg';
    if (f.Person === '1') return {In: '1pl.in', Ex: '1pl.ex'}[f.Clusivity] || '1pl';
    return f.Person + 'pl';
  }

  // Seletor de terminologia: <span data-term-switch></span>
  function termSwitch(onChange) {
    document.querySelectorAll('[data-term-switch]').forEach(el => {
      el.innerHTML = '<span class="muted small">Termos:</span> <button type="button" data-t="escolar">português</button><button type="button" data-t="ud">UD</button>';
      const paint = () => el.querySelectorAll('button').forEach(b => b.classList.toggle('active', b.dataset.t === term()));
      el.querySelectorAll('button').forEach(b => b.onclick = () => { set('terminologia', b.dataset.t); paint(); onChange && onChange(); });
      paint();
    });
  }

  const cache = {};
  const load = name => cache[name] || (cache[name] = fetch('./data/aprendizagem-' + name + '.json').then(r => { if (!r.ok) throw Error(r.status); return r.json(); }));

  // Frase como sequência de .word (abre o painel lexical ao clicar).
  function sentenceHTML(tokens, opts = {}) {
    return tokens.map((t, i) => {
      const f = t[0];
      if (t[2] === 'PUNCT') return '<span class="punct">' + esc(f) + '</span>';
      const cls = 'word' + (i === opts.alvo ? ' alvo' : '');
      if (i === opts.lacuna) return '<span class="lacuna">_____</span>';
      return '<span class="' + cls + '">' + esc(f) + '</span>';
    }).join(' ').replace(/ <span class="punct">/g, '<span class="punct">');
  }

  window.CorBoLearn = {esc, shuffle, pick, get, set, term, upos, person, dictPos, personKey, termSwitch, load, sentenceHTML, PERSON, UPOS, DICT_POS};
})();
