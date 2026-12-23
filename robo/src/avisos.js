// Lê as novidades que o site publica e manda para quem segue o assunto.
import { DIA, LOTE, MINUTO, PAUSA_MIN, REPASSA_H, HORA, SEGUIDAS, VALE_DIAS } from './regras.js';
import { chamar, foiEmbora } from './telegram.js';
import * as textos from './textos.js';

const texto = (v, maximo) => (typeof v === 'string' && v.trim() ? v.trim().slice(0, maximo) : '');
const FALA_DE_PRECO = /r\$|\d\s*(?:mil\s+)?reais\b|\d\s*%\s*(?:off\b|de desconto)|\b(?:menor|melhor) preço|\b(?:caiu|baixou) (?:para|de) \d/i;

/** Meio-dia ou fim do dia, em Brasília. Data que não existe vira NaN. */
const dia = (data, hora) => (/^\d{4}-\d\d-\d\d$/.test(data) ? Date.parse(`${data}T${hora}-03:00`) : NaN);

/** Só passa o que aponta para o próprio site e não fala de preço. O robô confere de novo, mesmo o site já conferindo. */
function conferir(v, site, assuntos, agora) {
  const novidade = {
    tipo: v?.tipo === 'guia' ? 'guia' : 'achado',
    titulo: texto(v?.titulo, 200),
    texto: texto(v?.texto, 560), // com o título e o rodapé, cabe nas 1024 letras que o Telegram aceita embaixo da foto
    loja: texto(v?.loja, 40) || 'loja',
    url: texto(v?.url, 500),
    foto: texto(v?.foto, 500),
    produto: v?.produto === true,
    expira: texto(v?.expira, 10),
  };
  const doSite = (url) => url.startsWith(`${site}/`);
  const data = dia(v?.data, '12:00:00');
  const fim = novidade.expira ? dia(novidade.expira, '23:59:59') : Infinity;
  const valeAte = Math.min(data + VALE_DIAS * DIA, fim);
  if (!texto(v?.id, 200) || !assuntos.some((a) => a.id === v.assunto) || !novidade.titulo || !novidade.texto) return null;
  if (!(valeAte > agora) || data > agora + DIA) return null; // vencida, sem data ou com data no futuro
  if (!doSite(novidade.url) || FALA_DE_PRECO.test(`${novidade.titulo} ${novidade.texto} ${novidade.loja}`)) return null;
  if (!doSite(novidade.foto)) novidade.foto = '';
  return { id: v.id, assunto: v.assunto, destaque: v.destaque === true, valeAte, dados: novidade };
}

/** Devolve false quando o site não respondeu direito; nesse caso nada muda no que já estava anotado. */
export async function lerSite({ guarda, site, agora, limite = 10_000 }) {
  let publicado;
  try {
    const resposta = await fetch(`${site}/novidades.json`, { signal: AbortSignal.timeout(limite) });
    if (!resposta.ok) return false;
    publicado = await resposta.json();
  } catch {
    return false;
  }
  if (!Array.isArray(publicado?.assuntos) || !Array.isArray(publicado.novidades)) return false;
  const assuntos = publicado.assuntos
    .filter((a) => /^[a-z0-9-]{1,40}$/.test(texto(a?.id, 41)) && texto(a.nome, 40))
    .map((a) => ({ id: a.id, nome: texto(a.nome, 40), palavras: (Array.isArray(a.palavras) ? a.palavras : []).filter((p) => texto(p, 60)) }));
  if (!assuntos.length) return false;
  await guarda.anotarNovidades(assuntos, publicado.novidades.map((v) => conferir(v, site, assuntos, agora)).filter(Boolean), agora);
  return true;
}

async function mandar(chave, chat, aviso, assunto) {
  const { texto: legenda, teclado } = textos.aviso(aviso.dados, assunto);
  const comum = { chat_id: chat, parse_mode: 'HTML', reply_markup: { inline_keyboard: teclado } };
  const soTexto = () => chamar(chave, 'sendMessage', { ...comum, text: legenda, link_preview_options: { is_disabled: true } });
  if (!aviso.dados.foto) return soTexto();

  const comFoto = await chamar(chave, 'sendPhoto', { ...comum, photo: aviso.dados.foto, caption: legenda });
  if (comFoto.estado === 'incerto') aviso.dados.foto = ''; // pode ser a imagem que demora: os próximos vão só com o texto
  if (comFoto.estado !== 'recusado' || comFoto.codigo !== 400 || foiEmbora(comFoto)) return comFoto;
  const semFoto = await soTexto();
  if (semFoto.estado === 'certo') aviso.dados.foto = ''; // o Telegram não aceitou a imagem, e o problema não era a pessoa
  return semFoto;
}

const chaveRuim = (r) => r.estado === 'recusado' && [401, 404].includes(r.codigo);

/**
 * Manda uma rodada, se for a vez. Devolve 'chave' se o Telegram recusou a chave.
 * Uma rodada de cada vez. Depois de uma pausa, pergunta antes se o Telegram voltou, para ninguém perder o aviso por causa dele.
 */
export async function mandarAvisos({ guarda, chave, agora }) {
  const pausa = (await guarda.ler('pausa')) ?? 0;
  if (agora < pausa || !(await guarda.pegarVez(agora))) return null;
  try {
    if (pausa) {
      const eu = await chamar(chave, 'getMe');
      if (chaveRuim(eu)) return 'chave';
      await guarda.gravar('pausa', eu.estado === 'certo' ? 0 : agora + PAUSA_MIN * MINUTO);
      if (eu.estado !== 'certo') return null;
    }
    return await rodada({ guarda, chave, agora });
  } finally {
    await guarda.soltarVez();
  }
}

/**
 * Um aviso, para um lote de pessoas. Cada pessoa recebe cada aviso no máximo uma vez: se o envio cair no meio, ele não
 * se repete, porque é melhor faltar um do que chegar dois. O problema de uma pessoa não atrasa as outras.
 */
async function rodada({ guarda, chave, agora }) {
  await guarda.soltarSeparados();
  const aviso = await guarda.proximoAviso(agora);
  if (!aviso) return null;
  const assunto = (await guarda.assuntos()).find((a) => a.id === aviso.assunto) ?? { id: aviso.assunto, nome: aviso.assunto.replace(/-/g, ' ') };

  const fila = await guarda.separar(aviso, agora);
  const devolver = []; // voltam para a fila
  const recusados = []; // o Telegram não aceitou mandar para esta pessoa
  let foram = [];
  let seguidas = 0; // falhas uma atrás da outra
  let pausa = 0;
  let falha = null;
  for (const [i, chat] of fila.entries()) {
    if (!(await guarda.vaiMandar(chat, aviso))) {
      devolver.push(chat); // parou nesse meio-tempo
      continue;
    }
    const r = await mandar(chave, chat, aviso, assunto);
    if (r.estado === 'certo') {
      seguidas = 0;
      continue;
    }
    if (foiEmbora(r)) {
      foram.push(chat);
      continue;
    }
    if (chaveRuim(r) || r.codigo === 429) {
      falha = r.codigo === 429 ? 'pausa' : 'chave';
      pausa = agora + Math.max(r.espera * 1000, MINUTO);
      devolver.push(...fila.slice(i)); // esta pessoa também: o Telegram disse que não mandou
      break;
    }
    if (r.estado === 'recusado') recusados.push(chat);
    else if ((await chamar(chave, 'getMe')).estado !== 'certo') {
      falha = 'pausa';
      pausa = agora + PAUSA_MIN * MINUTO;
    }
    if (++seguidas === SEGUIDAS) falha ??= 'aviso';
    if (falha) {
      devolver.push(...fila.slice(i + 1));
      break;
    }
  }

  // todo mundo "bloqueou" ao mesmo tempo? É mais provável ser um problema do robô: ninguém é apagado
  if (foram.length >= 5 && foram.length === fila.length) foram = [];
  const acabou = !falha && fila.length < LOTE;
  await guarda.fecharRodada(aviso, {
    devolver,
    recusados,
    foram,
    // com falha, a fila volta para antes da primeira pessoa que ficou sem receber
    parouEm: falha && devolver.length ? Math.min(...devolver) - 1 : acabou ? 0 : fila.at(-1),
    voltaEm: acabou || falha === 'aviso' ? agora + REPASSA_H * HORA : 0,
  });
  if (falha === 'pausa') await guarda.gravar('pausa', pausa);
  return falha === 'chave' ? 'chave' : null;
}
