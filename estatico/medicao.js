// FaceBuy: os dois contadores de visita. Este arquivo só entra na página quando site.json tem "goatcounter_codigo" ou "analytics_id".
// GoatCounter: todas as visitas, sem cookies. Google Analytics: só depois do "Aceitar".
// Na prévia do computador nenhum dos dois carrega. Com um deles bloqueado ou fora do ar, o site funciona igual.
(function () {
  'use strict';

  var html = document.documentElement, corpo = document.body;
  if (html.hasAttribute('data-mudou')) return; // endereço antigo: a visita conta no novo
  var ga = corpo.getAttribute('data-ga'), gc = corpo.getAttribute('data-gc'), raiz = corpo.getAttribute('data-raiz') || './';
  var PREVIA = /^$|^localhost$|\.(localhost|local|test)$|^(127|10|0)\.|^192\.168\.|^172\.(1[6-9]|2\d|3[01])\.|^\[/.test(location.hostname);
  var CHAVE = 'facebuy-cookies', FORA = 'skipgc'; // a escolha dos cookies e a do contador, guardadas só neste navegador
  var titulo = document.title, ligado = false, aviso = null, voltar = null;

  function ler(chave) { try { return localStorage.getItem(chave); } catch (e) { return null; } }
  function guardar(chave, v) {
    try { if (v) localStorage.setItem(chave, v); else localStorage.removeItem(chave); } catch (e) { /* sem espaço para guardar: o aviso volta na próxima página */ }
  }

  // ------------------------------------------------------------------ o que pode sair daqui
  // O endereço enviado é o da página, escrito pelo gerador (data-pagina), e não o que está na barra: lá pode haver uma busca ou o
  // nome de alguém. Do resto do endereço só passam as marcas de divulgação que o próprio site cria ("gerar.py link").
  var pagina = corpo.getAttribute('data-pagina') || '/', endereco = new URL(pagina.slice(1), new URL(raiz, location.href)).href;
  var busca = new URLSearchParams(location.search), marcas = [];
  ['utm_source', 'utm_medium', 'utm_campaign'].forEach(function (k) {
    var v = busca.get(k) || '';
    if (/^[a-z0-9_-]{1,40}$/i.test(v) && !/\d{6}/.test(v)) marcas.push(k + '=' + v);
  });
  marcas = marcas.length ? '?' + marcas.join('&') : '';
  var origem = ''; // o site de onde a pessoa veio, sem a página de lá
  try { origem = new URL(document.referrer).origin; } catch (e) { /* veio direto */ }
  if (origem === location.origin) origem = '';

  // ------------------------------------------------------------------ GoatCounter
  var fila = gc && !PREVIA && ler(FORA) !== 't' ? [] : null, contador = null;
  function contar(dados) {
    if (fila) fila.push(dados);
    else if (contador) try { contador.count(dados); } catch (e) { /* bloqueado: segue sem contar */ }
  }
  function visivel(f) { // aba aberta no fundo só conta quando a pessoa olha para ela
    if (document.visibilityState !== 'hidden') return f();
    document.addEventListener('visibilitychange', function v() {
      if (document.visibilityState === 'hidden') return;
      document.removeEventListener('visibilitychange', v);
      f();
    });
  }
  if (fila) {
    window.goatcounter = { no_onload: true, no_events: true };
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://gc.zgo.at/count.js';
    s.setAttribute('data-goatcounter', 'https://' + gc + '.goatcounter.com/count');
    s.addEventListener('load', function () {
      var g = window.goatcounter, montar = g && g.get_data, espera = fila;
      fila = null;
      if (!montar) return;
      g.get_data = function (v) { var d = montar(v); d.q = marcas; return d; }; // o count.js mandaria a barra inteira, com a busca dentro
      contador = g;
      espera.forEach(contar);
    });
    document.head.appendChild(s);
    visivel(function () { contar({ path: pagina, title: titulo, referrer: origem }); });
  }

  // Botão da página de Privacidade: quem não quer nem a contagem sem cookies desliga aqui
  var parar = document.querySelector('.parar-contador');
  if (parar && gc) {
    var pintar = function () {
      parar.textContent = ler(FORA) === 't' ? 'Voltar a contar as minhas visitas' : 'Não contar as minhas visitas neste navegador';
    };
    parar.hidden = false;
    parar.addEventListener('click', function () {
      guardar(FORA, ler(FORA) === 't' ? '' : 't');
      pintar();
    });
    pintar();
  }

  // ------------------------------------------------------------------ Google Analytics
  function gtag() { window.dataLayer.push(arguments); }
  function ligar() {
    if (!ga || PREVIA || ligado || busca.has('q')) return; // na página de uma busca o Google não entra, para o que foi digitado não ir junto
    ligado = true;
    if (location.search && location.search !== marcas) history.replaceState(history.state, '', location.pathname + marcas + location.hash);
    window['ga-disable-' + ga] = false;
    window.dataLayer = window.dataLayer || [];
    gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted' });
    gtag('js', new Date());
    gtag('config', ga, {
      allow_google_signals: false, allow_ad_personalization_signals: false,
      page_title: titulo, page_location: endereco + marcas, page_referrer: origem
    });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(ga);
    document.head.appendChild(s);
  }
  function desligar() {
    ligado = false;
    window['ga-disable-' + ga] = true;
    document.cookie.split(';').forEach(function (c) {
      var nome = c.split('=')[0].trim();
      if (nome.indexOf('_ga') !== 0) return;
      ['', '; domain=' + location.hostname, '; domain=.' + location.hostname].forEach(function (d) {
        document.cookie = nome + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + d;
      });
    });
  }
  function medir(nome, dados) {
    if (!ligado) return;
    Object.keys(dados).forEach(function (k) { dados[k] = String(dados[k] || '').trim().slice(0, 100); });
    gtag('event', nome, dados);
  }

  // ------------------------------------------------------------------ aviso dos cookies
  function escolher(v) {
    guardar(CHAVE, v);
    if (v === 'aceito') ligar(); else desligar();
    aviso.remove();
    aviso = null;
    if (voltar) voltar.focus();
    voltar = null;
  }
  function mostrar() {
    if (aviso) return;
    var antes = { aceito: ' Hoje está aceito.', recusado: ' Hoje está recusado.' }[ler(CHAVE)] || '';
    aviso = document.createElement('section');
    aviso.className = 'cookies';
    aviso.tabIndex = -1;
    aviso.setAttribute('aria-label', 'Aviso de cookies');
    aviso.innerHTML = '<div class="cookies-in"><p>' + (gc ? 'Contamos as visitas sem cookies. Aceita também os cookies do Google?' :
      'Contar sua visita com cookies do Google?') + antes + ' <a href="' + raiz + 'privacidade/">O que é gravado</a></p><div>' +
      '<button type="button" class="btn btn-linha">Recusar</button><button type="button" class="btn btn-linha">Aceitar</button></div></div>';
    var botoes = aviso.querySelectorAll('button');
    botoes[0].addEventListener('click', function () { escolher('recusado'); });
    botoes[1].addEventListener('click', function () { escolher('aceito'); });
    corpo.appendChild(aviso);
  }
  if (ga) {
    var mudar = document.querySelector('.mudar-cookies');
    mudar.hidden = false;
    mudar.addEventListener('click', function () { mostrar(); voltar = mudar; aviso.focus(); });
    if (ler(CHAVE) === 'aceito') ligar();
    else if (ler(CHAVE) !== 'recusado') { // a primeira tela fica livre: o aviso só entra quando a pessoa começa a rolar a página
      if (html.scrollHeight <= innerHeight || scrollY) mostrar();
      else addEventListener('scroll', function () { if (!ler(CHAVE)) mostrar(); }, { once: true, passive: true });
    }
  }

  // ------------------------------------------------------------------ o que é contado, além da página aberta
  function lugar(a) {
    var onde = [['.resposta', 'resposta rápida'], ['.comparar', 'comparação'], ['.promocoes', 'promoções'], ['.item-achado', 'achados'],
      ['.texto', 'texto']].filter(function (x) { return a.closest(x[0]); })[0];
    if (!onde) return 'outro';
    if (onde[1] !== 'texto') return onde[1];
    var secao = ''; // no texto, diz também a seção: o último título antes do link
    a.closest('.texto').querySelectorAll('h2').forEach(function (h) {
      if (h.compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING) secao = h.textContent;
    });
    return 'texto' + (secao ? ': ' + secao : '');
  }
  function clique(ev) {
    var a = ev.target.closest('a');
    if (!a) return;
    var loja = a.getAttribute('data-loja'), produto = a.getAttribute('data-produto');
    if (loja) {
      contar({ path: loja + '/' + produto, title: 'Clique na loja', event: true, referrer: endereco });
      medir('clique_loja', { loja: loja, produto: produto, lugar_pagina: lugar(a) });
    } else if (a.classList.contains('ler-guia')) medir('ler_guia_achado', { produto: produto });
  }
  document.addEventListener('click', clique);
  document.addEventListener('auxclick', function (ev) { if (ev.button === 1) clique(ev); }); // botão do meio abre em outra aba

  // Busca que não achou nada: só saem palavras desta lista. O resto, que pode ser até o nome de alguém, vira "outra coisa".
  var PRODUTOS = ('geladeira freezer frigobar fogao cooktop forno microondas air fryer airfryer fritadeira liquidificador batedeira processador mixer ' +
    'cafeteira cafe panela pressao frigideira sanduicheira churrasqueira purificador agua filtro bebedouro lavar lavadora louca secadora ferro ' +
    'vaporizador aspirador robo ventilador climatizador umidificador desumidificador aquecedor chuveiro colchao travesseiro cadeira mesa ' +
    'gamer escritorio suporte monitor tv televisao projetor chromecast roku fire stick tablet ipad celular smartphone iphone samsung galaxy motorola ' +
    'xiaomi redmi capinha pelicula fone headset airpods caixa som bluetooth soundbar microfone webcam camera seguranca fechadura campainha ' +
    'interfone lampada tomada smartwatch relogio pulseira balanca barbeador secador cabelo chapinha escova dente notebook pc computador impressora ' +
    'scanner teclado mouse mousepad placa video mae memoria ram ssd hd externo pendrive cartao fonte gabinete cooler roteador repetidor mesh switch ' +
    'nobreak estabilizador extensao playstation ps4 ps5 xbox nintendo controle volante oculos vr drone bicicleta patinete esteira pneu carro ' +
    'moto carrinho bebe brinquedo lego furadeira parafusadeira compressor mochila mala tenis perfume livro kindle alexa echo cabo carregador usb ' +
    'adaptador hub bateria pilha power bank gps antena portatil sem fio eletrico eletrica inteligente').split(' ');
  function produtos(t) {
    return t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().split(/[^a-z0-9]+/).map(function (p) {
      return PRODUTOS.indexOf(p) !== -1 ? p : PRODUTOS.indexOf(p.replace(/s$/, '')) !== -1 ? p.replace(/s$/, '') : '';
    }).filter(Boolean).slice(0, 5).join(' ') || 'outra coisa';
  }

  // Avisos do site.js: busca_sem_resultado {termo} e comparacao_usada {produto}
  document.addEventListener('facebuy', function (ev) {
    var d = ev.detail;
    if (d.nome === 'busca_sem_resultado') contar({ path: 'busca sem guia/' + produtos(d.dados.termo), title: 'Busca sem guia', event: true });
    else medir(d.nome, d.dados);
  });
})();
