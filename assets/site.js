// FaceBuy: busca com sugestões, comparação, promoção vencida, menu, índice e cupom. O site funciona sem JavaScript.
(function () {
  'use strict';

  var raiz = document.body.getAttribute('data-raiz') || './';

  function el(tag, classe, texto) {
    var e = document.createElement(tag);
    if (classe) e.className = classe;
    if (texto) e.textContent = texto;
    return e;
  }

  // Avisa o medicao.js, que só existe na página quando a medição está ligada (site.json) e só envia se a pessoa aceitou
  function avisar(nome, dados) {
    document.dispatchEvent(new CustomEvent('facebuy', { detail: { nome: nome, dados: dados } }));
  }

  // Promoção que passou da data sai da tela, mesmo que o site ainda não tenha sido gerado de novo
  var agora = new Date(), hoje = [agora.getFullYear(), ('0' + (agora.getMonth() + 1)).slice(-2), ('0' + agora.getDate()).slice(-2)].join('-');
  document.querySelectorAll('[data-ate]').forEach(function (item) {
    if (item.getAttribute('data-ate') >= hoje) return;
    var bloco = item.closest('.promocoes');
    item.remove();
    if (bloco && !bloco.querySelector('[data-ate]')) bloco.remove();
  });

  // Índice do guia: aberto ao lado do texto na tela larga, recolhido no celular
  var indice = document.querySelector('.indice');
  if (indice && window.matchMedia('(min-width: 1000px)').matches) indice.open = true;

  // Menu: fecha com Esc, com clique fora e quando o foco sai dele
  var menu = document.querySelector('.menu');
  menu.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && menu.open) { menu.open = false; menu.querySelector('summary').focus(); }
  });
  menu.addEventListener('focusout', function (ev) { if (ev.relatedTarget && !menu.contains(ev.relatedTarget)) menu.open = false; });

  document.addEventListener('click', function (ev) {
    if (!menu.contains(ev.target)) menu.open = false;
    var btn = ev.target.closest('[data-copiar]');
    if (!btn || !navigator.clipboard) return;
    navigator.clipboard.writeText(btn.getAttribute('data-copiar')).then(function () {
      var original = btn.textContent;
      btn.textContent = 'Cupom copiado';
      setTimeout(function () { btn.textContent = original; }, 1600);
    }, function () {});
  });

  // ------------------------------------------------------------------ comparação
  // Trocar o modelo de uma coluna troca as duas colunas de lugar: nenhum modelo some nem aparece repetido.
  // A cada troca, o que muda entre os modelos à vista fica em cima e o que é igual vai para o bloco recolhido.
  document.querySelectorAll('.comparar').forEach(function (quadro) {
    var cabecas = quadro.querySelectorAll('thead th');
    var fileiras = quadro.querySelectorAll('tbody tr:not(.comp-abre)');
    var ordem = Array.prototype.map.call(cabecas, function (_, i) { return i; }); // modelo de cada coluna
    var nomes = Array.prototype.map.call(cabecas, function (c) { return c.querySelector('.comp-nome').textContent; });
    var difs = quadro.querySelector('.comp-difs'), iguais = quadro.querySelector('.comp-iguais'), abre = quadro.querySelector('.comp-abre');
    var linhas = Array.prototype.slice.call(quadro.querySelectorAll('.comp-linha')).sort(function (a, b) {
      return a.getAttribute('data-o') - b.getAttribute('data-o');
    });
    var botao = el('button', 'comp-botao'), usada = false;
    botao.type = 'button';
    botao.setAttribute('aria-expanded', 'false');
    botao.addEventListener('click', function () {
      botao.setAttribute('aria-expanded', String(iguais.classList.toggle('aberto')));
    });
    abre.firstElementChild.replaceChildren(botao);

    function separar() {
      var aVista = Math.min(nomes.length, parseInt(getComputedStyle(quadro).getPropertyValue('--cols'), 10) || nomes.length), n = 0;
      linhas.forEach(function (tr) {
        var tds = tr.querySelectorAll('td'), igual = true;
        for (var i = 1; i < aVista; i++) if (tds[i].textContent !== tds[0].textContent) igual = false;
        (igual ? iguais : difs).appendChild(tr);
        if (igual) n++;
      });
      abre.hidden = !n;
      botao.textContent = 'Igual nos ' + (['', '', 'dois', 'três', 'quatro'][aVista] || aVista) + ' (' + n + ')';
    }
    function pintar(col) {
      var s = cabecas[col].querySelector('select');
      if (s) s.value = String(ordem[col]);
      cabecas[col].querySelector('.comp-nome').textContent = nomes[ordem[col]];
    }
    separar();
    window.matchMedia('(max-width: 700px)').addEventListener('change', separar);
    cabecas.forEach(function (c, col) {
      var s = c.querySelector('select');
      if (!s) return;
      s.value = String(col); // o navegador pode ter guardado a escolha da visita anterior
      s.addEventListener('change', function () {
        var novo = Number(s.value), outra = ordem.indexOf(novo);
        ordem[outra] = ordem[col];
        ordem[col] = novo;
        fileiras.forEach(function (tr) {
          var tds = tr.querySelectorAll('td'), a = tds[col], b = tds[outra], marca = document.createComment('');
          a.replaceWith(marca);
          b.replaceWith(a);
          marca.replaceWith(b);
        });
        pintar(col);
        pintar(outra);
        separar();
        if (!usada) avisar('comparacao_usada', { produto: nomes[novo] });
        usada = true;
      });
    });
  });

  // ------------------------------------------------------------------ busca
  // Palavras que não ajudam a achar nada ("qual o melhor kindle para ler" vira "kindle ler")
  var VAZIAS = ('a o as os um uma uns umas de da do das dos em no na nos nas para pra pro por com sem e ou que qual quais como ' +
    'melhor melhores bom boa bons boas comprar compra quero preciso meu minha vale pena mais the ' +
    'quando cai cair caiu se tem ter esta fica ficar usar uso serve').split(' ');
  // Palavras escritas certo que ficam a uma letra de outro produto: fone não é fonte
  var CERTAS = 'fone fones micro ondas mesa cadeira monitor mouse teclado celular camera cama forno relogio placa caixa'.split(' ');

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
          it._t = unir(it.t).split(' '); it._x = unir(it.x).split(' '); it._o = unir(it.r + ' ' + it.c + ' ' + it.h).split(' ');
          it._f = (it.f || []).map(function (f) { return uteis(unir(f)); });
        });
        return { itens: d.itens, unir: unir };
      });
      dados.catch(function () { dados = null; });
    }
    return dados;
  }

  function uteis(s) { // sem as palavras que não ajudam, a não ser que só haja delas
    var todas = s.split(' ').filter(Boolean), boas = todas.filter(function (t) { return VAZIAS.indexOf(t) === -1; });
    return boas.length ? boas : todas;
  }

  function quase(a, b) { // uma letra trocada, a mais ou a menos, ou duas vizinhas invertidas ("kindel")
    if (a.length < 5 || a[0] !== b[0] || Math.abs(a.length - b.length) > 1 || CERTAS.indexOf(a) !== -1) return false;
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

  // 2 = a mesma palavra (ou o plural, ou o começo da que ainda está sendo digitada), 1 = quase, 0 = outra
  function parece(t, p, comeco) {
    if (t === p || (p.indexOf(t) === 0 && (comeco || /^e?s$/.test(p.slice(t.length)))) || (t.indexOf(p) === 0 && p.length > 2 && /^e?s$/.test(t.slice(p.length)))) return 2;
    return quase(t, p) ? 1 : 0;
  }

  // Devolve { itens, exato }: um resultado por página. exato = todas as palavras apareceram; se não, entram no máximo
  // três guias, e só os que tratam do assunto (campo "principais").
  function procurar(q, base) {
    var termos = uteis(base.unir(q));
    if (!termos.length) return { itens: [], exato: false };
    function melhor(t, palavras) {
      var comeco = t === termos[termos.length - 1] && t.length > 1 && CERTAS.indexOf(t) === -1;
      return palavras.reduce(function (m, p) { return Math.max(m, p ? parece(t, p, comeco) : 0); }, 0);
    }
    var notas = base.itens.map(function (it) {
      var achou = 0, nota = it.k === 'Achado' ? 0 : 1, firme = false, assunto = false;
      it._f.forEach(function (frase) { // a frase inteira tem de estar na busca: "falta de luz", e não só "luz"
        if (!frase.every(function (p) { return termos.some(function (t) { return melhor(t, [p]); }); })) return;
        assunto = true;
        nota += 20 + frase.length;
      });
      termos.forEach(function (t) {
        var n = 0, m = melhor(t, it._t);
        if (m) n = m * 5;
        else if ((m = melhor(t, it._x))) n = m * 3;
        else if (it._f.some(function (frase) { return melhor(t, frase); })) n = 4;
        if (n) firme = true;
        else if (melhor(t, it._o) === 2) n = 1;
        if (n) { achou++; nota += n; }
      });
      return { it: it, achou: achou, nota: nota, exato: achou === termos.length && firme, assunto: assunto };
    });
    var todos = notas.filter(function (n) { return n.exato; });
    var lista = todos.length ? todos : notas.filter(function (n) { return n.assunto; });
    lista.sort(function (a, b) { return b.achou - a.achou || b.nota - a.nota; });
    var vistos = {}, guias = {};
    base.itens.forEach(function (it) { if (it.k === 'Guia') guias[it.u] = it; });
    lista = lista.map(function (n) { return guias[n.it.u] || n.it; }).filter(function (it) {
      if (vistos[it.u]) return false;
      return (vistos[it.u] = true);
    });
    return { itens: todos.length ? lista : lista.slice(0, 3), exato: todos.length > 0 };
  }

  // Sugestões enquanto a pessoa digita
  document.querySelectorAll('.busca').forEach(function (form, n) {
    var campo = form.querySelector('input'), lista = el('ul', 'sugestoes'), marcado = -1;
    lista.id = 'sugestoes-' + n;
    lista.hidden = true;
    lista.setAttribute('role', 'listbox');
    lista.setAttribute('aria-label', 'Sugestões');
    form.appendChild(lista);
    campo.setAttribute('role', 'combobox');
    campo.setAttribute('aria-controls', lista.id);
    campo.setAttribute('aria-autocomplete', 'list');
    campo.setAttribute('aria-expanded', 'false');

    function fechar() {
      lista.hidden = true;
      marcado = -1;
      campo.setAttribute('aria-expanded', 'false');
      campo.removeAttribute('aria-activedescendant');
    }
    function mostrar() {
      var q = campo.value.trim();
      if (q.length < 2) return fechar();
      carregar().then(function (base) {
        if (campo.value.trim() !== q || document.activeElement !== campo) return;
        var itens = procurar(q, base).itens.slice(0, 5);
        fechar();
        lista.textContent = '';
        itens.forEach(function (it, i) {
          var li = el('li'), a = el('a', '', it.t);
          li.id = lista.id + '-' + i;
          li.setAttribute('role', 'option');
          li.setAttribute('aria-selected', 'false');
          a.href = raiz + it.u;
          a.tabIndex = -1;
          a.appendChild(el('small', '', it.c));
          li.appendChild(a);
          lista.appendChild(li);
        });
        lista.hidden = !itens.length;
        campo.setAttribute('aria-expanded', itens.length ? 'true' : 'false');
      }, function () {});
    }
    campo.addEventListener('focus', function () { carregar().catch(function () {}); });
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
    form.addEventListener('submit', function (ev) { if (!campo.value.trim()) { ev.preventDefault(); campo.focus(); } });
  });

  // Página /busca/
  var resultados = document.getElementById('resultados');
  if (!resultados) return;
  var campo = document.querySelector('.busca input');
  var status = document.getElementById('busca-status');
  var q = (new URLSearchParams(location.search).get('q') || '').trim();
  if (!q) return campo.focus();
  campo.value = q;
  document.title = q + ' · Buscar no FaceBuy';
  carregar().then(function (base) {
    var r = procurar(q, base), n = r.itens.length;
    status.textContent = !n ? 'Ainda não temos guia sobre “' + q + '”.' :
      r.exato ? n + (n > 1 ? ' resultados para “' : ' resultado para “') + q + '”' : 'Nada exato para “' + q + '”. O mais parecido que temos:';
    document.getElementById('sem-busca').hidden = n > 0;
    if (!n) avisar('busca_sem_resultado', { termo: q });
    r.itens.forEach(function (it) {
      var li = el('li', 'item'), d = el('span', 'desenho'), corpo = el('div'), h = el('h2'), a = el('a', 'item-link', it.t);
      d.innerHTML = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + it.i + '</svg>'; // desenho do próprio site
      a.href = raiz + it.u;
      h.appendChild(a);
      corpo.append(h, el('p', '', it.r), el('p', 'item-info', it.c));
      li.append(d, corpo);
      resultados.appendChild(li);
    });
  }).catch(function () { status.textContent = 'Não foi possível carregar a busca. Escolha pelo assunto:'; });
})();
