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
      ['boe-ekeroia.html', 'Boe Eke Roia'],
      ['aroe-etawujedu.html', 'Aroe Etawujedu'],
      ['cantos-funebres.html', 'Cantos fúnebres'],
      ['cantos-festivos.html', 'Cantos festivos'],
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
      ['ud.html', 'Árvores sintáticas'],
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

  // Versão em inglês: páginas equivalentes e rótulos do menu.
  const PAIRS = {'index.html': 'en.html', 'about.html': 'about-en.html', 'como-usar.html': 'how-to-use.html', 'downloads.html': 'downloads-en.html'};
  const TO_PT = Object.fromEntries(Object.entries(PAIRS).map(([a, b]) => [b, a]));
  const EN = {'Corpus': 'Corpus', 'Ferramentas': 'Tools', 'Estatísticas': 'Statistics', 'Aprender': 'Learn', 'Sobre': 'About',
    'Catálogo de textos': 'Text catalogue', 'Textos bíblicos': 'Biblical texts', 'Dicionário': 'Dictionary',
    'Vocabulário temático': 'Thematic vocabulary', 'Busca e concordância': 'Search and concordance', 'Busca de palavras': 'Word search',
    'Análise de formas': 'Form analysis', 'Morfemas': 'Morphemes', 'Índice morfológico': 'Morphological index',
    'Relações linguísticas': 'Linguistic relations', 'Paradigmas revisados': 'Reviewed paradigms', 'Árvores sintáticas': 'Syntactic trees',
    'Tokenizador': 'Tokenizer', 'Gerador': 'Generator', 'Estatísticas e n-grams': 'Statistics and n-grams',
    'Cobertura da anotação': 'Annotation coverage', 'Palavras-chave': 'Keywords', 'Crescimento lexical': 'Lexical growth',
    'Aprendizagem': 'Learning', 'Lições': 'Lessons', 'Percurso por complexidade': 'Complexity path', 'Vocabulário (cartões)': 'Vocabulary (flashcards)', 'Exercícios': 'Exercises', 'Como usar o site': 'How to use the site', 'Corpus da Língua Bororo': 'Bororo Language Corpus', 'Sobre o CorBo': 'About CorBo', 'Sistema visual': 'Design system'};
  const page = (location.pathname.split('/').pop() || 'index.html');
  const isEn = document.documentElement.lang.startsWith('en');
  const L = t => isEn ? (EN[t] || t) : t;
  const H = h => isEn ? (PAIRS[h.split('#')[0]] || h) : h;
  const isCur = href => H(href).split('#')[0] === page;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));

  const BRAND = () => `<a class="cb-brand" href="${isEn ? 'en.html' : './'}"><img src="img/marca.svg" alt="" width="42" height="42"><span><b>CorBo</b><small>${L('Corpus da Língua Bororo')}</small></span></a>`;

  // Faixa de título: o rótulo, o h1 e o parágrafo de abertura saem do <main> para uma faixa de largura total.
  // Só mexe em textos curtos no começo da página; se houver outra coisa antes do h1, a página fica como está.
  function headBand() {
    const main = document.querySelector('main'), h1 = main && main.querySelector('h1');
    if (!main || !h1 || main.classList.contains('home') || document.querySelector('.cb-head')) return;
    const box = h1.parentElement;
    if (box !== main && (box.parentElement !== main || box.previousElementSibling || main.classList.contains('layout'))) return;
    const short = el => /^(DIV|P)$/.test(el.tagName) && !el.id && el.textContent.length < 420 && !el.querySelector('input,select,button,table,p,div');
    const before = [];
    for (let el = h1.previousElementSibling; el; el = el.previousElementSibling) { if (!short(el)) return; before.unshift(el); }
    const next = h1.nextElementSibling, after = next && next.tagName === 'P' && short(next) ? [next] : [];
    const band = document.createElement('div');
    band.className = 'cb-head';
    band.append(...before, h1, ...after);
    main.before(band);
  }

  // Rodapé único: citação, licença e atalhos. Ao lançar uma versão, atualizar VERSION junto com about.html.
  const VERSION = '0.12.0', DOI = '10.5281/zenodo.12110451';
  function footer() {
    const cite = isEn ? `Gerardi, Fabrício Ferraz. 2026. CorBo: Corpus da Língua Bororo (Bororo Language Corpus). Version ${VERSION}. DOI: ${DOI}.`
      : `GERARDI, Fabrício Ferraz. CorBo: Corpus da Língua Bororo. Versão ${VERSION}. 2026. DOI: ${DOI}.`;
    const f = document.createElement('footer');
    f.className = 'cb-foot';
    const col = (t, items) => `<div><h2>${esc(L(t))}</h2><ul>${items.map(([h, l]) => `<li><a href="${H(h)}">${esc(L(l))}</a></li>`).join('')}</ul></div>`;
    const pick = (g, hs) => hs.map(h => MENU.find(m => m[0] === g)[1].find(i => i[0] === h));
    f.innerHTML = `<div>${BRAND()}<p>${esc(cite).replace(DOI, `<a href="https://doi.org/${DOI}">${DOI}</a>`)}</p><p><button type="button">${isEn ? 'Copy citation' : 'Copiar citação'}</button></p>
      <p>${isEn ? 'Data and content' : 'Dados e conteúdos'}: <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">CC BY 4.0</a>${isEn ? ', unless otherwise stated.' : ', salvo indicação específica em contrário.'}</p></div>` +
      col('Corpus', pick('Corpus', ['catalogo.html', 'boe-ero.html', 'dicionario.html', 'downloads.html'])) +
      col('Ferramentas', pick('Ferramentas', ['search.html', 'ud.html', 'morph-index.html', 'tokenizer.html'])) +
      col('Sobre', [['about.html', 'Sobre o CorBo'], ['como-usar.html', 'Como usar o site'], ['design.html', 'Sistema visual'], ['https://github.com/LanguageStructure/Bororo-Corpus', 'GitHub']]);
    f.querySelector('button').addEventListener('click', e => navigator.clipboard.writeText(cite).then(() => { e.target.textContent = isEn ? 'Copied' : 'Copiado'; }));
    document.querySelectorAll('footer').forEach(o => { if (o.innerHTML.includes(DOI)) o.remove(); });
    document.body.append(f);
  }

  function build() {
    if (document.querySelector('.cb-header')) return;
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
    header.innerHTML = `<div class="cb-bar">${BRAND()}` +
      `<button class="cb-toggle" type="button" aria-expanded="false">Menu</button><nav class="cb-nav" aria-label="${isEn ? 'Main navigation' : 'Navegação principal'}">${nav}</nav></div>`;
    const old = document.body.querySelector(':scope > header');
    if (old) old.replaceWith(header); else document.body.prepend(header);
    headBand();
    footer();

    const groups = [...header.querySelectorAll('.cb-group')];
    const closeAll = except => groups.forEach(g => { if (g !== except) { g.classList.remove('open'); g.firstElementChild.setAttribute('aria-expanded', 'false'); } });
    groups.forEach(g => g.firstElementChild.addEventListener('click', e => {
      e.stopPropagation();
      const open = !g.classList.contains('open');
      closeAll(g);
      g.classList.toggle('open', open);
      g.firstElementChild.setAttribute('aria-expanded', String(open));
    }));
    header.querySelector('.cb-toggle').addEventListener('click', e => e.currentTarget.setAttribute('aria-expanded', String(header.classList.toggle('open'))));
    document.addEventListener('click', () => closeAll());
    document.addEventListener('keydown', e => { if (e.key === 'Escape') closeAll(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();
