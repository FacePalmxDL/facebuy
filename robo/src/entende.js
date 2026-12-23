// Entende o que a pessoa escreveu. Sem inteligência artificial: só palavras.

const semAcento = (texto) => texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();

export const normalizar = (texto) => semAcento(texto).replace(/[^a-z0-9]+/g, ' ').trim();

/** "Wi-Fi" vale como "wi fi" e como "wifi". */
const formas = (texto) => [normalizar(texto), normalizar(texto.replace(/[-.]/g, ''))].filter(Boolean);

/**
 * Os assuntos citados e o que sobra do texto, com "#" no lugar deles: "tira o kindle" sobra "tira o #".
 * A expressão mais comprida ganha: "fonte para pc" não vira "fonte".
 */
export function citados(texto, assuntos) {
  const palavras = assuntos.flatMap((assunto) => [assunto.nome, ...assunto.palavras].flatMap(formas).map((palavra) => ({ assunto, palavra })));
  palavras.sort((a, b) => b.palavra.length - a.palavra.length);
  const procurar = (frase) => {
    const achados = new Set();
    let resto = ` ${frase} `;
    for (const { assunto, palavra } of palavras) {
      const sobra = resto.replace(new RegExp(` ${palavra}(?:s|es)?(?= )`, 'g'), ' #');
      if (sobra !== resto) achados.add(assunto);
      resto = sobra;
    }
    return { assuntos: [...achados], resto: resto.trim() };
  };
  const tentativas = [normalizar(texto), ...formas(texto).slice(1)].map(procurar);
  return tentativas.find((t) => t.assuntos.length) ?? tentativas[0];
}

// ---- pedido para parar
// Só para na hora quando a frase inteira é o pedido. Uma palavra fora destas listas já deixa dúvida, e o robô pergunta.
// Cada palavra só pode ser lida de um jeito: com dois, uma mensagem comprida e repetida travaria o robô.

const ANTES = `(?:(?:${[
  'oi|ola|opa|ok|valeu|bom dia|boa tarde|boa noite|tudo bem|por favor|favor|pf|pfv',
  'eu|voces?|vcs?|ja|agora|entao|que|me',
  'gostaria de|quero|queria|preciso|precisava|podem?|poderiam?|vou|tem como|da (?:para|pra)',
  '(?:como|onde)(?: eu(?= (?:faco|faz|posso|fazer|para|pra) ))?(?: faco| faz| posso| fazer)?(?: para| pra)?',
].join('|')}) )*`;

const DE_APARELHO = 'desativ(?:ar|a|e)|deslig(?:ar|a|ue)|silenci(?:ar|a|e)|(?:apag(?:ar|a|ue)|delet(?:ar|a|e)|exclu(?:ir|a|i))(?! .*mensage)';
const ORDEM = `(?:${[
  'par(?:ar|e|em)|stop|unsubscribe|sair|saia',
  'para(?=$| (?:de|com|por|pf|pfv|tudo|isso|ja|agora|(?:[oa]s? )?#)(?: |$))', // "para receber" e "para mim" não são ordem
  '(?:chega|basta)(?=$| (?:de|disso)(?: |$))', // nem "chega hoje?" e "basta seguir?"
  'cancel(?:ar|a|e|em)|descadastr(?:ar|a|e)|desinscrev(?:er|a|e)|deix(?:ar|a|e) de|tir(?:ar|a|e)|remov(?:er|a|e)',
  DE_APARELHO,
].join('|')})`;

const JUNTO = `(?:${[
  '#|de|do|da|dos|das|desse|dessa|com|em|no|na|por|favor|pf|pfv|o|os|a|as|e|me|eu|meu|meus|minha|minhas|esse|esses|essa|essas',
  'tudo|todos|todas|isso|disso|isto|mais|nada|sobre|ja|agora|aqui|daqui|dai|obrigad[oa]|valeu',
  'dados|conta|cadastro|inscricao|assinatura|servico|numero|nome|contato|grupo|canal|lista|robo|bot',
  'avisos?|alertas?|notificac(?:ao|oes)|mensage(?:m|ns)|quero|desejo|precis[ao]',
  'receber|seguir|avis(?:ar|a|e|em)|mand(?:ar|a|e|em)|envi(?:ar|a|e|em)',
].join('|')})`;

const CERTEZA = [
  new RegExp(`^${ANTES}${ORDEM}(?: ${JUNTO})*$`),
  // "não quero mais", "não me mande nada". Já "não é nada disso" e "não preciso de nada" são conversa
  new RegExp(
    `^${ANTES}nao(?= (?:quero|desejo|me|receber|seguir|avis|mand|envi|precis[ao] (?:mais|receber|me|avis|mand|envi)))` +
      `(?=.* (?:mais|nada|receber|seguir|avis|alert|mensage|notific|mand|envi))(?: ${JUNTO})+$`,
  ),
];
const DUVIDA = new RegExp(
  `\\b(?:${[
    'parar|parem|pare|paro|parei|pausar|stop|unsubscribe|descadastr\\w*|desinscrev\\w*|cancelo|bloquear|apag(?:ar|a|ue) tudo',
    'nao (?:quero|desejo|precisa|aguento)|chega (?:de|por)|sair (?:da|daqui|disso)|(?:sai|some) daqui',
    'em paz|perturb\\w*|incomod\\w*|esquece|spam|quit|desisti|(?:sem|perdi o|nao tenho(?: mais)?) interesse',
  ].join('|')})\\b|^para de\\b|\\b(?:para|chega)$|\\bcancel\\w* .*\\b(?:avis|alert|mensage|notific|inscri|cadastr|assina)`,
);
const DO_APARELHO = new RegExp(`\\b(?:${DE_APARELHO}|conta|cadastro|assinatura|servico|numero|nome)\\b`);

/** "Como desligar a alexa?", "cancelar a assinatura do kindle": é com o aparelho, e não com os avisos. */
const falaDoAparelho = (resto) => resto.includes('#') && DO_APARELHO.test(resto) && !/\b(?:avis|alert|notific|mensage)/.test(resto);

/** 'sim' quando a frase é só o pedido, 'talvez' quando fala em parar no meio de outra coisa. Recebe o que sobrou de citados(). */
export function pedeParar(resto) {
  if (CERTEZA.some((c) => c.test(resto))) return falaDoAparelho(resto) ? 'talvez' : 'sim';
  return DUVIDA.test(resto) ? 'talvez' : '';
}

/** "Não, quero receber" responde, e "você não manda mais nada?" reclama. É a pontuação que mostra, por isso olha o texto como veio. */
export function naoDeConversa(texto) {
  const t = semAcento(texto);
  return /\bnao\s*(?:\n|[^\w\s])/.test(t) || /\b(?:voces?|vcs?) nao (?!precisa)/.test(t) || (t.endsWith('?') && /\bnao\b/.test(t));
}

/** "Tudo menos kindle", "não quero mais kindle, quero soundbar": um sai e outro fica. */
export const umFica = (resto) => /\b(?:menos|exceto|so)\b|#.*\b(?:quero|receber|seguir|avis|mand|envi)/.test(resto);

/** "Para kindle" pode ser "pare" ou "procuro para". Só vale como parada para quem já segue. */
export const ambiguo = (resto) => /^para(?: (?:o|a|os|as))? #$/.test(resto);

/** "Tira o kindle" sem saber quais são os assuntos: serve para quando o banco não respondeu. */
export function pareceParada(texto) {
  const t = normalizar(texto);
  return pedeParar(t) !== '' || new RegExp(`^${ANTES}${ORDEM}\\b`).test(t);
}

/** Fala em tirar ou parar com um assunto no meio, mas não é só isso ("tira tudo menos o kindle"). */
export const falaEmTirar = (resto) => DUVIDA.test(resto) || /\b(?:tir|remov|apag|exclu|cancel|troc|deslig|desativ|silenci)(?:ar|er|ir|a|e|o|ue)\b/.test(resto);

/** "Não me interessa mais kindle", "enjoei de kindle": quem já segue pode estar querendo tirar. */
export const recusa = (resto) => /\b(?:nao|enjoei|cansei)\b/.test(resto);

export const jaComprou = (resto) => /\bcomprei\b/.test(resto);

export const pedeTudo = (resto) => /\b(?:tudo|todos|todas)\b/.test(resto);

const ACEITE = 'muito|obrigad[oa]|brigad[oa]|valeu|vlw|ok|beleza|blz|show|perfeito|legal|otimo|entendi|combinado|certo|ta bom';
const CURTAS = {
  oi: /^(?:(?:oi+|ola|opa|bom dia|boa tarde|boa noite|tudo bem)(?: |$))+$/,
  obrigado: new RegExp(`^(?=.*(?:brigad[oa]|valeu|vlw))(?:(?:${ACEITE})(?: |$))+$`),
  ok: new RegExp(`^(?:(?:${ACEITE})(?: |$))+$`),
  sim: /^(?:(?:sim|s|claro|pode|avisar|quero|isso|ser|com certeza|por favor)(?: |$))+$/,
  nao: /^(?:nao|n)(?: (?:obrigad[oa]|valeu))?$/,
};

/** Resposta que não pede nada: 'oi', 'obrigado', 'ok', 'sim' ou 'nao'. */
export function respostaCurta(texto) {
  const frase = normalizar(texto.replace(/👍|👌/gu, ' ok '));
  return Object.keys(CURTAS).find((k) => CURTAS[k].test(frase)) ?? '';
}

export function pedePreco(texto) {
  return /r\$|\b(preco|precos|reais|barat\w*|custa|custando|desconto)\b/.test(`${texto.toLowerCase()} ${normalizar(texto)}`);
}
