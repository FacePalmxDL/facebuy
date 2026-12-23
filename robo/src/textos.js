// Tudo o que o robô escreve. Cada função devolve { texto, teclado }.
import { ABRE_H, FECHA_H, GUARDA_DIAS, POR_SEMANA } from './regras.js';

const botao = (text, dado) => ({ text, callback_data: dado });
const link = (text, url) => ({ text, url });
const esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const inicial = (t) => t.charAt(0).toUpperCase() + t.slice(1);

/** ["a", "b", "c"] vira "a, b e c". Nome que já tem "e" no meio pede vírgula antes do último. */
function juntar(nomes) {
  if (nomes.length < 2) return nomes.join('');
  const ultimo = nomes.at(-1);
  const virgula = nomes.some((n) => n.includes(' e ')) ? ',' : '';
  return `${nomes.slice(0, -1).join(', ')}${virgula} e ${ultimo}`;
}

const nomesDe = (assuntos) => esc(juntar(assuntos.map((a) => a.nome)));
const MEUS = botao('Meus assuntos', 'meus');
const AVISAR = (assunto) => botao(`Avisar de ${assunto.nome}`, `seguir:${assunto.id}`);
const PARAR = botao('Parar de avisar', 'parar');
const LIMITE = `São no máximo ${POR_SEMANA} avisos por semana, das ${ABRE_H}h às ${FECHA_H}h.`;
const SO_ISTO = `Guardo só o código desta conversa, o que você segue e, por ${GUARDA_DIAS} dias, o que já mandei.`;
const GUARDO = `<i>${SO_ISTO} Se você parar, apago tudo.</i>`;
const ACHADO = 'Achado é um produto escolhido nos guias, com o motivo da escolha. O preço você vê na loja.';

/** Assuntos que a pessoa segue e o site não tem mais. */
const foraDoSite = (todos, seguidos) => seguidos.filter((s) => !todos.some((a) => a.id === s.id));

/** Um botão por assunto. horas: ver volta.js. Nome curto divide a linha com outro; nome comprido fica sozinho, para não cortar no celular. */
function tecladoDeAssuntos(todos, seguidos, horas = '') {
  const linhas = [];
  let espera = null;
  for (const a of [...todos, ...foraDoSite(todos, seguidos)]) {
    const segue = seguidos.some((s) => s.id === a.id);
    const b = botao((segue ? '✅ ' : '') + inicial(a.nome), segue ? `-${a.id}` : `+${a.id}${horas && `:${horas}`}`);
    if (a.nome.length > 16) linhas.push([b]);
    else if (espera) {
      espera.push(b);
      espera = null;
    } else linhas.push((espera = [b]));
  }
  if (seguidos.length) linhas.push([PARAR]);
  return linhas;
}

/** Curta de propósito: no celular, o texto e os botões precisam caber juntos na tela. */
export function boasVindas(todos) {
  return {
    texto:
      'Oi! Toque no que você quer seguir. Eu aviso quando sair um guia novo ou um achado, que é um produto escolhido nos guias.\n\n' +
      `No máximo ${POR_SEMANA} avisos por semana. <i>${SO_ISTO}</i>`,
    teclado: tecladoDeAssuntos(todos, []),
  };
}

export function meusAssuntos(todos, seguidos, horas) {
  const fora = foraDoSite(todos, seguidos);
  const semAviso = fora.length ? `\n\nDe ${nomesDe(fora)} não chega mais aviso, porque o site parou de falar disso.` : '';
  return {
    texto: seguidos.length
      ? `Você segue ${nomesDe(seguidos)}.${semAviso}\n\nToque num assunto para seguir ou para tirar.`
      : 'Você não segue nenhum assunto, e eu não tenho nada guardado sobre você.\n\nToque no que quiser seguir.',
    teclado: tecladoDeAssuntos(todos, seguidos, horas),
  };
}

export function seguindo(assunto) {
  return {
    texto:
      `Combinado! Quando sair um achado ou um guia novo de ${esc(assunto.nome)}, eu aviso aqui.\n\n` +
      `${LIMITE} Para parar, escreva <b>parar</b>.\n\n${GUARDO}`,
    teclado: [[MEUS]],
  };
}

export function jaSegue(assunto) {
  return { texto: `Você já segue ${esc(assunto.nome)}. Quando sair novidade, eu aviso aqui.`, teclado: [[MEUS]] };
}

export function assuntoNaoExiste(todos, seguidos) {
  return comAssuntos('Esse assunto eu não achei. Os que eu tenho são estes.', todos, seguidos);
}

/** Escreveu algo que não é nenhum assunto: "geladeira", "bom dia", uma foto. */
export function soDestes(todos, seguidos) {
  return comAssuntos('Eu aviso só destes assuntos.', todos, seguidos);
}

/** Quem ainda não segue nada fica sabendo, antes do primeiro toque, o que vai ficar guardado. */
function comAssuntos(texto, todos, seguidos) {
  return { texto: seguidos.length ? `${texto} Toque num deles para seguir ou para tirar.` : `${texto} Toque no que você quer seguir.\n\n${GUARDO}`, teclado: tecladoDeAssuntos(todos, seguidos) };
}

export function querSeguir(assunto) {
  return {
    texto: `Tenho ${esc(assunto.nome)} na lista. Toque em <b>Avisar de ${esc(assunto.nome)}</b> para saber quando sair um achado ou um guia novo.`,
    teclado: [[AVISAR(assunto)], [MEUS]],
  };
}

/** Falou em parar no meio de outra frase. */
export function querParar() {
  return { texto: 'Se quiser que eu pare, toque em <b>Parar de avisar</b>. Para tirar só um assunto, abra <b>Meus assuntos</b>.', teclado: [[PARAR], [MEUS]] };
}

/** Escreveu "sim". O robô não guarda a conversa, então não sabe a que a pessoa respondeu. */
export function toqueNoBotao() {
  return { texto: 'Toque no botão da mensagem de cima, por favor. Eu não guardo a conversa, então não sei a que você respondeu.', teclado: [[MEUS]] };
}

export function ficaAssim() {
  return { texto: 'Tudo bem, fica como está.', teclado: [[MEUS]] };
}

export const JA_SAIU = 'Esse assunto já saiu da sua lista. Para voltar, escreva /assuntos.';

export function deNada(segue) {
  return { texto: `De nada!${segue ? ' Quando sair novidade, eu aviso aqui.' : ''}`, teclado: [[MEUS]] };
}

export function combinado(segue) {
  return { texto: segue ? 'Combinado! Quando sair novidade, eu aviso aqui.' : 'Certo!', teclado: [[MEUS]] };
}

/** Parou tudo. outros: o que mais a pessoa seguia, quando o toque foi no aviso de um assunto. volta: o que o botão devolve. */
export function parou(seguiaAlgo, assunto, outros, volta) {
  if (!seguiaAlgo) return { texto: 'Você já não recebe nada, e eu não tenho nada guardado sobre você.', teclado: [[MEUS]] };
  const comoVoltar = volta ? 'Dá para continuar com' : 'Em Meus assuntos dá para seguir de novo';
  return {
    texto:
      'Pronto, parei. Você não recebe mais nenhum aviso, e apaguei o que eu guardava sobre você.' +
      (outros.length ? `\n\nEra só ${esc(assunto.nome)} que você queria tirar? ${comoVoltar} ${nomesDe(outros)}.` : ''),
    teclado: volta ? [[botao(outros.length > 1 ? 'Continuar com os outros' : `Continuar com ${outros[0].nome}`, volta)], [MEUS]] : [[MEUS]],
  };
}

export function voltou(assuntos) {
  return { texto: `Combinado, continuo avisando de ${nomesDe(assuntos)}.`, teclado: [[MEUS]] };
}

/** Saiu um assunto só. "comprou" muda apenas o começo da frase. */
export function tirou(assunto, restantes, comprou) {
  const comeco = comprou ? `Boa compra! Não aviso mais de ${esc(assunto.nome)}.` : `Pronto, não aviso mais de ${esc(assunto.nome)}.`;
  return restantes.length
    ? { texto: `${comeco}\n\nContinuo avisando de ${nomesDe(restantes)}.`, teclado: [[MEUS, PARAR]] }
    : { texto: `${comeco}\n\nEra o único assunto, então apaguei o que eu guardava sobre você.`, teclado: [[MEUS]] };
}

export function naoSegue(assunto, seguidos) {
  return {
    texto: `${inicial(esc(assunto.nome))} você já não segue.` + (seguidos.length ? ` Continuo avisando de ${nomesDe(seguidos)}.` : ''),
    teclado: [seguidos.length ? [MEUS, PARAR] : [MEUS]],
  };
}

/** Pediu preço. Se citou um assunto que não segue, a conversa continua por ele. */
export function precoNao(assunto, segue) {
  const oque = assunto ? `de ${esc(assunto.nome)}` : 'do assunto que você escolher';
  return {
    texto: `Preço eu não acompanho. O que eu ${assunto && !segue ? 'posso fazer é avisar' : 'faço é avisar'} quando sair um achado ou um guia novo ${oque}.`,
    teclado: assunto && !segue ? [[AVISAR(assunto)], [MEUS]] : [[MEUS]],
  };
}

export function ajuda() {
  return {
    texto:
      `Eu mando os avisos do FaceBuy, só dos assuntos que você segue. ${LIMITE}\n\n${ACHADO}\n\n` +
      'Escreva o nome do que você procura (soundbar, por exemplo) ou use:\n\n' +
      '/assuntos para ver os seus assuntos\n/parar para não receber mais nada\n/privacy para saber o que eu guardo',
    teclado: [[MEUS]],
  };
}

export function privacidade(site, segue) {
  return {
    texto:
      '<b>O que eu guardo</b>\n' +
      `O código desta conversa, os assuntos que você segue e, por ${GUARDA_DIAS} dias, quais avisos já mandei, para não repetir. Fica na Cloudflare, o serviço onde o robô funciona, e só serve para mandar os seus avisos.\n\n` +
      '<b>O que eu não guardo</b>\nSeu nome e o que você escreve aqui. Seu telefone o Telegram nem me mostra.\n\n' +
      '<b>Quando some</b>\nNa hora em que você para os avisos ou bloqueia o robô. A cópia de segurança da Cloudflare some em até 7 dias.',
    teclado: [[link('Ler a página de privacidade', `${site}/privacidade/`)], ...(segue ? [[PARAR]] : [])],
  };
}

/** refazer: o que o botão repete, para a pessoa não precisar lembrar o que pediu. */
export function naoDeu(refazer) {
  return { texto: 'Deu um problema aqui, e não consegui anotar o seu pedido. Espere um minuto e toque no botão.', teclado: [[botao('Tentar de novo', refazer)]] };
}

/** O aviso. O link leva sempre a uma página do FaceBuy. */
export function aviso(a, assunto) {
  const nome = esc(assunto.nome);
  const guia = a.tipo === 'guia';
  const prazo = a.expira ? `\n\nA promoção vai até ${a.expira.split('-').reverse().join('/')}.` : '';
  const pe = guia ? '' : `\n\n<i>À venda na ${esc(a.loja)}. No site, o link da loja é de afiliado: se você comprar por ele, o FaceBuy pode ganhar uma comissão.</i>`;
  return {
    texto: `${guia ? 'Guia novo' : 'Achado'} de ${nome}\n<b>${esc(a.titulo)}</b>\n\n${esc(a.texto)}${prazo}${pe}`,
    teclado: [
      [link(guia ? 'Ler o guia' : 'Ver o achado', a.url)],
      [...(a.produto ? [botao('Já comprei', `comprei:${assunto.id}`)] : []), botao('Parar de avisar', `parar:${assunto.id}`)],
    ],
  };
}

export const COMANDOS = [
  { command: 'assuntos', description: 'Meus assuntos' },
  { command: 'parar', description: 'Parar de avisar e apagar meus dados' },
  { command: 'privacy', description: 'O que o robô guarda' }, // com este nome, o Telegram leva até aqui quem procura a privacidade no perfil do robô
  { command: 'ajuda', description: 'Como funciona' },
];
export const APRESENTACAO =
  `Aviso quando sai um achado ou um guia novo no FaceBuy, só dos assuntos que você escolher. No máximo ${POR_SEMANA} por semana.\n\n` +
  'Não pede telefone nem e-mail. Para parar, basta um toque.';
export const RESUMO = `Achados e guias novos do FaceBuy, só do que você escolher. No máximo ${POR_SEMANA} avisos por semana.`;
