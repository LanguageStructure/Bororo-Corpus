/* Cabeçalho único do site CorBo.
   Substitui o primeiro <header> da página (ou cria um) por uma navegação
   agrupada e igual em todas as páginas. Para editar o menu, altere MENU. */
(() => {
  'use strict';
  const MENU = [
    ['Corpus', [
      ['catalogo.html', 'Catálogo de textos'],
      ['boe-ero.html', 'Boe Ero'],
      ['enciclopedia-bororo-ii.html', 'Enciclopédia Bororo II'],
      ['enciclopedia-bororo-iii.html', 'Enciclopédia Bororo III'],
      ['oieigo.html', 'Oiegos'],
      ['catalogo.html#biblicos', 'Textos bíblicos'],
      ['dicionario.html', 'Dicionário'],
      ['downloads.html', 'Downloads'],
    ]],
    ['Ferramentas', [
      ['search.html', 'Busca e concordância'],
      ['word-search.html', 'Busca de palavras'],
      ['forms.html', 'Análise de formas'],
      ['morphemes.html', 'Morfemas'],
      ['morph-index.html', 'Índice morfológico'],
      ['relations.html', 'Relações linguísticas'],
      ['reviewed-paradigms.html', 'Paradigmas revisados'],
      ['ud.html', 'Visualizador CoNLL-U'],
      ['tokenizer.html', 'Tokenizador'],
      ['generator.html', 'Gerador'],
    ]],
    ['Estatísticas', [
      ['statistics.html', 'Estatísticas e n-grams'],
      ['coverage.html', 'Cobertura da anotação'],
      ['keywords.html', 'Palavras-chave'],
      ['lexical-growth.html', 'Crescimento lexical'],
    ]],
    ['Aprender', [
      ['aprendizagem.html', 'Aprendizagem'],
      ['licoes.html', 'Lições'],
      ['percurso.html', 'Percurso por complexidade'],
      ['vocabulario-tematico.html', 'Vocabulário (cartões)'],
      ['exercicios.html', 'Exercícios'],
      ['como-usar.html', 'Como usar o site'],
    ]],
    ['about.html', 'Sobre'],
  ];

  const css = `
  .cb-header{background:#fff!important;color:#202624!important;border-bottom:1px solid #e3e7e4;position:sticky;top:0;z-index:2100;padding:0!important;margin:0!important;display:block!important;max-width:none!important;font:15px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif}
  .cb-header *{box-sizing:border-box}
  .cb-bar{max-width:1200px;margin:auto;padding:12px 24px;display:flex;align-items:center;gap:24px}
  .cb-brand{color:#202624;text-decoration:none;display:flex;flex-direction:column;line-height:1.1;margin-right:auto}
  .cb-brand b{font:700 22px Georgia,serif}.cb-brand small{font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:#6d7672}
  .cb-nav{display:flex;align-items:center;gap:4px}
  .cb-nav > a,.cb-group > button{font:inherit;color:#33403a;background:none;border:0;padding:8px 12px;border-radius:8px;cursor:pointer;text-decoration:none;white-space:nowrap}
  .cb-nav > a:hover,.cb-group > button:hover,.cb-group.open > button{background:#eef3f1}
  .cb-nav .cb-current{color:#527066;font-weight:600}
  .cb-group{position:relative}
  .cb-nav > a.cb-lang{border:1px solid #c9d6cf;font-size:13px;font-weight:600;padding:5px 10px;margin-left:8px;color:#527066}
  .cb-group > button::after{content:"▾";font-size:11px;margin-left:5px;opacity:.6}
  .cb-menu{display:none;position:absolute;right:0;top:calc(100% + 6px);min-width:230px;background:#fff;border:1px solid #e3e7e4;border-radius:10px;box-shadow:0 12px 28px rgba(0,0,0,.1);padding:6px}
  .cb-group.open .cb-menu{display:block}
  .cb-menu a{display:block;padding:8px 12px;border-radius:7px;color:#202624;text-decoration:none}
  .cb-menu a:hover{background:#eef3f1}.cb-menu a.cb-current{color:#527066;font-weight:600}
  .cb-toggle{display:none;font-size:22px;background:none;border:0;cursor:pointer;padding:4px 8px}
  @media(max-width:820px){
    .cb-toggle{display:block}.cb-nav{display:none;position:absolute;left:0;right:0;top:100%;background:#fff;border-bottom:1px solid #e3e7e4;flex-direction:column;align-items:stretch;padding:8px 16px 14px}
    .cb-header.open .cb-nav{display:flex}.cb-menu{position:static;box-shadow:none;border:0;padding:0 0 0 12px}.cb-group > button{width:100%;text-align:left}
  }`;
  // Texto Bororo: serifada feita para línguas documentadas (diacríticos, IPA). Aplica-se a todo
  // elemento que contém palavras clicáveis (.word) e ao que estiver marcado com lang="bor".
  const FONT_CSS = `
  :is(p,div,span,li,td,blockquote,h3):has(> .word),[lang="bor"],.word{font-family:"Gentium Book Plus","Charis SIL",Georgia,serif}`;
  // Versão em inglês: páginas equivalentes e rótulos do menu.
  const PAIRS = {'index.html': 'en.html', 'about.html': 'about-en.html', 'como-usar.html': 'how-to-use.html', 'downloads.html': 'downloads-en.html'};
  const TO_PT = Object.fromEntries(Object.entries(PAIRS).map(([a, b]) => [b, a]));
  const EN = {'Corpus': 'Corpus', 'Ferramentas': 'Tools', 'Estatísticas': 'Statistics', 'Aprender': 'Learn', 'Sobre': 'About',
    'Catálogo de textos': 'Text catalogue', 'Textos bíblicos': 'Biblical texts', 'Dicionário': 'Dictionary',
    'Vocabulário temático': 'Thematic vocabulary', 'Busca e concordância': 'Search and concordance', 'Busca de palavras': 'Word search',
    'Análise de formas': 'Form analysis', 'Morfemas': 'Morphemes', 'Índice morfológico': 'Morphological index',
    'Relações linguísticas': 'Linguistic relations', 'Paradigmas revisados': 'Reviewed paradigms', 'Visualizador CoNLL-U': 'CoNLL-U viewer',
    'Tokenizador': 'Tokenizer', 'Gerador': 'Generator', 'Estatísticas e n-grams': 'Statistics and n-grams',
    'Cobertura da anotação': 'Annotation coverage', 'Palavras-chave': 'Keywords', 'Crescimento lexical': 'Lexical growth',
    'Aprendizagem': 'Learning', 'Lições': 'Lessons', 'Percurso por complexidade': 'Complexity path', 'Vocabulário (cartões)': 'Vocabulary (flashcards)', 'Exercícios': 'Exercises', 'Como usar o site': 'How to use the site', 'Corpus da Língua Bororo': 'Bororo Language Corpus'};
  const page = (location.pathname.split('/').pop() || 'index.html');
  const isEn = document.documentElement.lang.startsWith('en');
  const L = t => isEn ? (EN[t] || t) : t;
  const H = h => isEn ? (PAIRS[h.split('#')[0]] || h) : h;
  const isCur = href => H(href).split('#')[0] === page;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

  function build() {
    if (document.querySelector('.cb-header')) return;
    const style = document.createElement('style');
    style.textContent = css + FONT_CSS;
    document.head.append(style);
    if (!document.querySelector('script[data-cb-unit]')) {
      const u = document.createElement('script');
      u.src = 'unit-tools.js';
      u.dataset.cbUnit = '1';
      document.head.append(u);
    }
    if (!document.querySelector('script[data-cb-reader]')) {
      const r = document.createElement('script');
      r.src = 'reader-view.js';
      r.dataset.cbReader = '1';
      document.head.append(r);
    }
    if (!document.querySelector('link[data-cb-font]')) {
      const f = document.createElement('link');
      f.rel = 'stylesheet';
      f.dataset.cbFont = '1';
      f.href = 'https://fonts.googleapis.com/css2?family=Gentium+Book+Plus:ital,wght@0,400;0,700;1,400&display=swap';
      document.head.append(f);
    }
    const header = document.createElement('header');
    header.className = 'cb-header';
    let nav = '';
    for (const item of MENU) {
      if (typeof item[1] === 'string') {
        nav += `<a href="${H(item[0])}"${isCur(item[0]) ? ' class="cb-current" aria-current="page"' : ''}>${esc(L(item[1]))}</a>`;
      } else {
        const cur = item[1].some(([h]) => isCur(h));
        nav += `<div class="cb-group"><button type="button" aria-expanded="false"${cur ? ' class="cb-current"' : ''}>${esc(L(item[0]))}</button><div class="cb-menu">` +
          item[1].map(([h, t]) => `<a href="${H(h)}"${isCur(h) ? ' class="cb-current" aria-current="page"' : ''}>${esc(L(t))}</a>`).join('') + '</div></div>';
      }
    }
    const other = isEn ? (TO_PT[page] || 'index.html') : (PAIRS[page] || 'en.html');
    nav += `<a class="cb-lang" href="${other}" hreflang="${isEn ? 'pt-BR' : 'en'}" title="${isEn ? 'Versão em português' : 'English version'}">${isEn ? 'PT' : 'EN'}</a>`;
    header.innerHTML = `<div class="cb-bar"><a class="cb-brand" href="${isEn ? 'en.html' : './'}"><b>CorBo</b><small>${L('Corpus da Língua Bororo')}</small></a>` +
      `<button class="cb-toggle" type="button" aria-label="${isEn ? 'Open menu' : 'Abrir menu'}">☰</button><nav class="cb-nav" aria-label="${isEn ? 'Main navigation' : 'Navegação principal'}">${nav}</nav></div>`;
    const old = document.body.querySelector(':scope > header');
    if (old) old.replaceWith(header); else document.body.prepend(header);

    const groups = [...header.querySelectorAll('.cb-group')];
    const closeAll = except => groups.forEach(g => { if (g !== except) { g.classList.remove('open'); g.firstElementChild.setAttribute('aria-expanded', 'false'); } });
    groups.forEach(g => g.firstElementChild.addEventListener('click', e => {
      e.stopPropagation();
      const open = !g.classList.contains('open');
      closeAll(g);
      g.classList.toggle('open', open);
      g.firstElementChild.setAttribute('aria-expanded', String(open));
    }));
    header.querySelector('.cb-toggle').addEventListener('click', () => header.classList.toggle('open'));
    document.addEventListener('click', () => closeAll());
    document.addEventListener('keydown', e => { if (e.key === 'Escape') closeAll(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();
