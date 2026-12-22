// FaceBuy — busca com sugestões, índice do guia e botão de copiar cupom. O site funciona sem JavaScript.
(function () {
  'use strict';

  var raiz = document.body.getAttribute('data-raiz') || './';

  // Índice do guia: aberto na tela larga, recolhido no celular
  var indice = document.querySelector('.indice');
  if (indice && window.matchMedia('(min-width: 761px)').matches) indice.open = true;

  // Copiar cupom
  document.addEventListener('click', function (ev) {
    var btn = ev.target.closest('[data-copiar]');
    if (!btn) return;
    var pronto = function () {
      var original = btn.lastChild.textContent;
      btn.lastChild.textContent = 'Copiado';
      setTimeout(function () { btn.lastChild.textContent = original; }, 1600);
    };
    if (navigator.clipboard) navigator.clipboard.writeText(btn.getAttribute('data-copiar')).then(pronto, function () {});
  });

  // ------------------------------------------------------------------ busca
  // Palavras que não ajudam a achar nada ("qual o melhor kindle para ler" vira "kindle ler")
  var VAZIAS = ('a o as os um uma uns umas de da do das dos em no na nos nas para pra pro por com sem e ou que qual quais como ' +
    'melhor melhores bom boa bons boas comprar compra quero preciso meu minha vale pena mais the').split(' ');

  function norm(s) {
    return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  }

  var dados = null;
  function carregar() {
    if (!dados) {
      dados = fetch(raiz + 'busca.json').then(function (r) { return r.json(); }).then(function (d) {
        var regras = [];
        Object.keys(d.iguais || {}).forEach(function (certo) {
          d.iguais[certo].forEach(function (v) { regras.push([norm(v), norm(certo)]); });
        });
        regras.sort(function (a, b) { return b[0].length - a[0].length; });
        var unir = function (s) { // "wi fi" e "barra de som" viram a palavra que o site usa
          s = ' ' + norm(s) + ' ';
          regras.forEach(function (r) { s = s.split(' ' + r[0] + ' ').join(' ' + r[1] + ' '); });
          return s.trim();
        };
        d.itens.forEach(function (it) {
          it._t = ' ' + unir(it.t); it._x = ' ' + unir(it.x); it._r = ' ' + unir(it.r); it._c = ' ' + unir(it.c);
          it._p = (it._t + it._x).split(' ');
        });
        return { itens: d.itens, unir: unir };
      });
      dados.catch(function () { dados = null; });
    }
    return dados;
  }

  function quase(a, b) { // uma letra trocada, a mais ou a menos, ou duas vizinhas invertidas ("kindel")
    if (a.length < 4 || a[0] !== b[0] || Math.abs(a.length - b.length) > 1) return false;
    if (a.length === 4 && b.length !== 5) return false; // palavra curta: só aceita letra faltando ("alxa")
    var i = 0, j = 0, erros = 0;
    if (a.length === b.length) {
      while (i < a.length && a[i] === b[i]) i++;
      if (a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2)) return true;
      i = 0;
    }
    while (i < a.length && j < b.length) {
      if (a[i] === b[j]) { i++; j++; continue; }
      if (++erros > 1) return false;
      if (a.length > b.length) i++;
      else if (a.length < b.length) j++;
      else { i++; j++; }
    }
    return erros + (a.length - i) + (b.length - j) <= 1;
  }

  // Devolve { itens, exato }: exato = todas as palavras apareceram
  function procurar(q, base) {
    var termos = base.unir(q).split(' ').filter(Boolean);
    var uteis = termos.filter(function (t) { return VAZIAS.indexOf(t) === -1; });
    if (uteis.length) termos = uteis;
    if (!termos.length) return { itens: [], exato: false };
    var notas = base.itens.map(function (it) {
      var achou = 0, nota = 0;
      termos.forEach(function (t) {
        var n = 0, pre = ' ' + t;
        if (it._t.indexOf(pre) !== -1) n = 10;
        else if (it._x.indexOf(pre) !== -1) n = 6;
        else if (it._c.indexOf(pre) !== -1) n = 4;
        else if (it._r.indexOf(pre) !== -1) n = 3;
        else if (it._t.split(' ').some(function (p) { return quase(t, p); })) n = 5;
        else if (it._p.some(function (p) { return quase(t, p); })) n = 2;
        if (n) { achou++; nota += n; }
      });
      return { it: it, achou: achou, nota: nota + (it.k === 'Achado' ? 0 : 1) };
    });
    var todos = notas.filter(function (n) { return n.achou === termos.length; });
    var lista = todos.length ? todos : notas.filter(function (n) { return n.achou > 0; });
    lista.sort(function (a, b) { return b.achou - a.achou || b.nota - a.nota; });
    return { itens: lista.map(function (n) { return n.it; }), exato: todos.length > 0 };
  }

  function quadradinho(it) {
    var d = document.createElement('div');
    d.className = 'tile';
    d.style.setProperty('--c', it.cor);
    d.innerHTML = '<svg class="tile-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
      'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + it.i + '</svg>'; // desenho do próprio site
    return d;
  }

  function el(tag, classe, texto) {
    var e = document.createElement(tag);
    if (classe) e.className = classe;
    if (texto) e.textContent = texto;
    return e;
  }

  // Sugestões enquanto a pessoa digita
  var form = document.querySelector('.busca');
  var campo = form && form.querySelector('input');
  if (campo) {
    var lista = el('ul', 'sugestoes');
    lista.id = 'sugestoes';
    lista.hidden = true;
    lista.setAttribute('role', 'listbox');
    lista.setAttribute('aria-label', 'Sugestões');
    form.appendChild(lista);
    campo.setAttribute('role', 'combobox');
    campo.setAttribute('aria-controls', 'sugestoes');
    campo.setAttribute('aria-autocomplete', 'list');
    campo.setAttribute('aria-expanded', 'false');
    var marcado = -1;

    var fechar = function () {
      lista.hidden = true;
      marcado = -1;
      campo.setAttribute('aria-expanded', 'false');
      campo.removeAttribute('aria-activedescendant');
    };
    var mostrar = function () {
      var q = campo.value.trim();
      if (q.length < 2) return fechar();
      carregar().then(function (base) {
        if (campo.value.trim() !== q || document.activeElement !== campo) return;
        var vistos = {}, itens = procurar(q, base).itens.filter(function (it) { // um resultado por página
          if (vistos[it.u]) return false;
          return (vistos[it.u] = true);
        }).slice(0, 5);
        lista.textContent = '';
        marcado = -1;
        itens.forEach(function (it, i) {
          var li = el('li');
          li.id = 'sug-' + i;
          li.setAttribute('role', 'option');
          li.setAttribute('aria-selected', 'false');
          var a = el('a');
          a.href = raiz + it.u;
          a.tabIndex = -1;
          var t = el('span', '', it.t);
          t.appendChild(el('small', '', it.k + ' · ' + it.c));
          a.append(quadradinho(it), t);
          li.appendChild(a);
          lista.appendChild(li);
        });
        lista.hidden = !itens.length;
        campo.setAttribute('aria-expanded', itens.length ? 'true' : 'false');
      }, function () {});
    };
    campo.addEventListener('focus', function () { carregar().catch(function () {}); mostrar(); });
    campo.addEventListener('input', mostrar);
    campo.addEventListener('keydown', function (ev) {
      var itens = lista.children;
      if (ev.key === 'Escape') return fechar();
      if (lista.hidden || !itens.length) return;
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
        ev.preventDefault();
        if (marcado >= 0) itens[marcado].setAttribute('aria-selected', 'false');
        marcado = (marcado + (ev.key === 'ArrowDown' ? 1 : marcado < 0 ? 0 : -1) + itens.length) % itens.length;
        itens[marcado].setAttribute('aria-selected', 'true');
        campo.setAttribute('aria-activedescendant', itens[marcado].id);
      } else if (ev.key === 'Enter' && marcado >= 0) {
        ev.preventDefault();
        location.href = itens[marcado].querySelector('a').href;
      }
    });
    document.addEventListener('click', function (ev) { if (!form.contains(ev.target)) fechar(); });
    form.addEventListener('focusout', function (ev) { if (!form.contains(ev.relatedTarget)) setTimeout(fechar, 150); });
    form.addEventListener('submit', function (ev) { if (!campo.value.trim()) ev.preventDefault(); });
  }

  // Página /busca/
  var resultados = document.getElementById('resultados');
  if (!resultados) return;
  var q = (new URLSearchParams(location.search).get('q') || '').trim();
  if (campo) campo.value = q;
  if (!q) return;
  var status = document.getElementById('busca-status');
  var todos = document.getElementById('busca-sugestoes');
  status.textContent = 'Buscando “' + q + '”…';
  carregar().then(function (base) {
    var r = procurar(q, base);
    if (r.itens.length && r.exato) {
      status.textContent = r.itens.length + (r.itens.length > 1 ? ' resultados para “' : ' resultado para “') + q + '”.';
    } else if (r.itens.length) {
      status.textContent = 'Nada exato para “' + q + '”. O mais parecido que temos:';
    } else {
      status.textContent = 'Ainda não temos guia sobre “' + q + '”. Veja os que já saíram:';
      return;
    }
    todos.hidden = true;
    r.itens.forEach(function (it) {
      var art = el('article', 'card');
      var corpo = el('div', 'card-corpo');
      var cat = el('p', 'card-cat', it.k + ' · ' + it.c);
      cat.style.setProperty('--c', it.cor);
      var h = el('h3'), a = el('a', 'card-link', it.t);
      a.href = raiz + it.u;
      h.appendChild(a);
      corpo.append(cat, h, el('p', 'card-texto', it.r));
      art.append(quadradinho(it), corpo);
      resultados.appendChild(art);
    });
  }).catch(function () { status.textContent = 'Não foi possível carregar a busca. Veja os guias abaixo:'; });
})();
