// FaceBuy — filtros da página inicial, busca e botão de copiar cupom. O site funciona sem JavaScript.
(function () {
  'use strict';

  // Abas Tudo / Achados / Guias
  var abas = document.querySelectorAll('.abas [data-filtro]');
  abas.forEach(function (aba) {
    aba.addEventListener('click', function () {
      var filtro = aba.getAttribute('data-filtro');
      abas.forEach(function (a) { a.setAttribute('aria-selected', a === aba ? 'true' : 'false'); });
      document.querySelectorAll('#lista .card').forEach(function (card) {
        card.hidden = filtro !== 'todos' && card.getAttribute('data-tipo') !== filtro;
      });
    });
  });

  // Copiar cupom
  document.addEventListener('click', function (ev) {
    var btn = ev.target.closest('[data-copiar]');
    if (!btn) return;
    var codigo = btn.getAttribute('data-copiar');
    var pronto = function () {
      var original = btn.lastChild.textContent;
      btn.lastChild.textContent = 'Copiado';
      setTimeout(function () { btn.lastChild.textContent = original; }, 1600);
    };
    if (navigator.clipboard) {
      navigator.clipboard.writeText(codigo).then(pronto, function () {});
    }
  });

  // Busca (página /busca/)
  var resultados = document.getElementById('resultados');
  if (!resultados) return;
  var params = new URLSearchParams(location.search);
  var q = (params.get('q') || '').trim();
  var campo = document.querySelector('.busca input');
  if (campo) campo.value = q;
  var status = document.getElementById('busca-status');
  if (!q) return;
  var norm = function (s) { return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); };
  var termos = norm(q).split(/\s+/).filter(Boolean);
  fetch('../busca.json').then(function (r) { return r.json(); }).then(function (itens) {
    var achados = itens.filter(function (it) {
      var alvo = norm(it.t + ' ' + it.r + ' ' + it.c);
      return termos.every(function (t) { return alvo.indexOf(t) !== -1; });
    });
    status.textContent = achados.length ? achados.length + ' resultado(s) para “' + q + '”.' : 'Nada encontrado para “' + q + '”.';
    achados.forEach(function (it) {
      var art = document.createElement('article');
      art.className = 'card';
      var corpo = document.createElement('div');
      corpo.className = 'card-corpo';
      var meta = document.createElement('div');
      meta.className = 'card-meta';
      meta.textContent = it.c + ' · ' + (it.k === 'guia' ? 'Guia' : 'Achado');
      var h = document.createElement('h3');
      var a = document.createElement('a');
      a.href = '../' + it.u;
      a.textContent = it.t;
      h.appendChild(a);
      var p = document.createElement('p');
      p.textContent = it.r;
      corpo.append(meta, h, p);
      art.appendChild(corpo);
      resultados.appendChild(art);
    });
  }).catch(function () { status.textContent = 'Não foi possível carregar a busca.'; });
})();
