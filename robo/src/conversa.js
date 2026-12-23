// O que acontece quando a pessoa escreve, toca num botão ou bloqueia o robô.
import { ambiguo, citados, falaEmTirar, jaComprou, naoDeConversa, pareceParada, pedeParar, pedePreco, pedeTudo, recusa, respostaCurta, umFica } from './entende.js';
import * as textos from './textos.js';
import * as volta from './volta.js';

const COMANDO = /^\/([a-z]+)(?:@\w+)?(?:\s+([\s\S]*))?$/i;
const DE_PARAR = ['parar', 'pare', 'para', 'stop', 'sair', 'cancelar', 'cancel', 'descadastrar', 'unsubscribe'];
const textoDe = (mensagem) => (typeof mensagem?.text === 'string' ? mensagem.text : ''); // foto, áudio e figurinha vêm sem texto

/**
 * f: { guarda, fala, site, atualizar }. Só atende conversa particular: em grupo o robô fica calado.
 * Se o banco falhar, o erro sobe, e quem chamou decide (ver ehParada).
 */
export async function atender(update, f) {
  const { message: mensagem, callback_query: toque, my_chat_member: mudanca } = update;
  if (mudanca) {
    const bloqueou = mudanca.chat?.type === 'private' && mudanca.new_chat_member?.status === 'kicked';
    if (bloqueou) await f.guarda.apagar(mudanca.chat.id);
  } else if (toque) {
    // conversa particular tem o mesmo número da pessoa; em grupo o número é outro
    if (toque.message && toque.message.chat.id === toque.from.id) await tocou(toque, f);
  } else if (mensagem?.chat?.type === 'private') {
    await escreveu(mensagem.chat.id, textoDe(mensagem), f);
  }
}

/** Pedido de parada não pode se perder: se o banco falhar nele, o Telegram precisa mandar de novo. */
export function ehParada(update) {
  if (update.my_chat_member) return true;
  if (update.callback_query) return /^(-|parar|comprei:)/.test(update.callback_query.data ?? '');
  const texto = textoDe(update.message);
  const [, comando] = COMANDO.exec(texto.trim()) ?? [];
  return comando ? DE_PARAR.includes(comando.toLowerCase()) : pareceParada(texto);
}

/** O que o botão "Tentar de novo" repete, quando o banco falhou: o mesmo toque, o mesmo assunto ou, sem isso, a lista. */
export function refazer(update) {
  const [, id] = /^\/start\s+([a-z0-9-]{1,40})$/.exec(textoDe(update.message)) ?? [];
  return update.callback_query?.data ?? (id ? `seguir:${id}` : 'meus');
}

async function escreveu(chat, texto, f) {
  const [, comando = '', resto = ''] = COMANDO.exec(texto.trim()) ?? [];
  const nome = comando.toLowerCase();
  // o guia que a pessoa acabou de ler no site não pode chegar depois como novidade
  if (nome === 'start') await f.atualizar?.();
  const todos = await f.guarda.assuntos();
  const segue = await seguidos(chat, todos, f);
  const responder = (mensagem) => f.fala.enviar(chat, mensagem);

  switch (nome) {
    case 'start':
      return responder(await comecou(chat, resto.trim(), todos, f));
    case 'assuntos':
    case 'settings':
      return responder(textos.meusAssuntos(todos, segue));
    case 'privacidade':
    case 'privacy':
      return responder(textos.privacidade(f.site, segue.length > 0));
    case '':
      return responder(await respostaPara(chat, texto, false, todos, segue, f));
    default:
      return responder(DE_PARAR.includes(nome) ? await respostaPara(chat, resto, true, todos, segue, f) : textos.ajuda());
  }
}

/** Texto solto, ou o que veio depois de /parar. mandou: usou o comando, então é certo que quer parar. */
async function respostaPara(chat, texto, mandou, todos, segue, f) {
  // quem segue um assunto que saiu do site ainda precisa conseguir tirar
  const { assuntos, resto } = citados(texto, [...todos, ...segue.filter((a) => !todos.includes(a))]);
  const [assunto] = assuntos;
  const jaSegue = segue.includes(assunto);
  const parada = mandou ? 'sim' : ambiguo(resto) && !jaSegue ? '' : pedeParar(resto);

  if (parada === 'sim') {
    if ((assunto && umFica(resto)) || (!mandou && naoDeConversa(texto))) return textos.meusAssuntos(todos, segue);
    if (!assunto || pedeTudo(resto)) return parar(chat, null, todos, f);
    if (assuntos.length === 1) return tirar(chat, assunto, todos, false, f);
    for (const a of assuntos) await f.guarda.tirar(chat, a.id);
    return textos.meusAssuntos(todos, await seguidos(chat, todos, f));
  }
  if (segue.length) {
    // comprou, ou fala em parar no meio de outra coisa: a pessoa escolhe, em um toque
    if (jaComprou(resto) || (assunto && falaEmTirar(resto)) || (jaSegue && recusa(resto) && !pedePreco(texto))) return textos.meusAssuntos(todos, segue);
    if (parada === 'talvez') return textos.querParar();
  }
  if (pedePreco(texto)) return textos.precoNao(assunto, jaSegue);
  if (!assunto) {
    switch (respostaCurta(texto)) {
      case 'oi':
        return segue.length ? textos.meusAssuntos(todos, segue) : textos.boasVindas(todos);
      case 'obrigado':
        return textos.deNada(segue.length > 0);
      case 'ok':
        return textos.combinado(segue.length > 0);
      case 'sim':
        return textos.toqueNoBotao();
      case 'nao':
        return textos.ficaAssim();
      default:
        return textos.soDestes(todos, segue);
    }
  }
  return jaSegue ? textos.jaSegue(assunto) : textos.querSeguir(assunto);
}

async function tocou(toque, f) {
  const chat = toque.from.id;
  const dado = toque.data ?? '';
  const [acao, alvo = ''] = dado.split(':');
  const todos = await f.guarda.assuntos();
  const assunto = porId(todos, alvo);

  if (/^[+-]/.test(dado)) {
    // a lista de assuntos se atualiza no lugar, sem encher a conversa
    const [id, horas] = dado.slice(1).split(':');
    let mandados = [];
    if (dado[0] === '-') {
      const saiu = await f.guarda.tirar(chat, id);
      // segundo toque no mesmo botão: a lista na tela já tem as horas dos avisos, e trocar de novo as perderia
      if (!saiu.tirou && !saiu.restantes.length) return f.fala.confirmarToque(toque.id, textos.JA_SAIU);
      mandados = saiu.mandados;
    } else if (todos.some((a) => a.id === id)) await f.guarda.seguir(chat, [id], volta.lerHoras(horas, Date.now()));
    await f.fala.trocar(chat, toque.message.message_id, textos.meusAssuntos(todos, await seguidos(chat, todos, f), volta.escreverHoras(mandados)));
    return f.fala.confirmarToque(toque.id);
  }

  const responder = async (mensagem) => {
    await f.fala.enviar(chat, mensagem);
    await f.fala.confirmarToque(toque.id);
  };
  switch (acao) {
    case 'meus':
      return responder(textos.meusAssuntos(todos, await seguidos(chat, todos, f)));
    case 'parar':
      return responder(await parar(chat, alvo ? assunto : null, todos, f));
    case 'comprei':
      return responder(await tirar(chat, assunto, todos, true, f));
    case 'seguir':
      return responder(await comecou(chat, alvo, todos, f));
    case 'voltar': {
      const { assuntos, mandados } = volta.ler(dado, todos, Date.now());
      if (!assuntos.length) return responder(textos.meusAssuntos(todos, await seguidos(chat, todos, f)));
      await f.guarda.seguir(chat, assuntos.map((a) => a.id), mandados);
      return responder(textos.voltou(assuntos));
    }
    default:
      return f.fala.confirmarToque(toque.id);
  }
}

/** O /start. Do botão do site ele já vem com o assunto; aberto direto no Telegram, vem vazio. */
async function comecou(chat, id, todos, f) {
  const assunto = todos.find((a) => a.id === id);
  if (assunto) {
    const novos = await f.guarda.seguir(chat, [assunto.id]);
    return novos.length ? textos.seguindo(assunto) : textos.jaSegue(assunto);
  }
  const segue = await seguidos(chat, todos, f);
  if (id) return textos.assuntoNaoExiste(todos, segue);
  return segue.length ? textos.meusAssuntos(todos, segue) : textos.boasVindas(todos);
}

/** Para tudo. assunto: o do aviso em que a pessoa tocou; os outros que ela seguia voltam com um toque. */
async function parar(chat, assunto, todos, f) {
  const { seguia, mandados } = await f.guarda.apagar(chat);
  const outros = assunto ? todos.filter((a) => a.id !== assunto.id && seguia.includes(a.id)) : [];
  return textos.parou(seguia.length > 0, assunto, outros, volta.escrever(outros, mandados));
}

async function tirar(chat, assunto, todos, comprou, f) {
  const { tirou, restantes } = await f.guarda.tirar(chat, assunto.id);
  const ficam = restantes.map((id) => porId(todos, id));
  return tirou ? textos.tirou(assunto, ficam, comprou) : textos.naoSegue(assunto, ficam);
}

async function seguidos(chat, todos, f) {
  return (await f.guarda.seguidos(chat)).map((id) => porId(todos, id));
}

/** Assunto que saiu do site continua aparecendo para quem o segue, com o nome tirado do código, para a pessoa poder tirar. */
function porId(todos, id) {
  return todos.find((a) => a.id === id) ?? { id, nome: id.replace(/-/g, ' '), palavras: [] };
}
