// Robô de avisos do FaceBuy no Telegram. Roda na Cloudflare: atende na hora e, a cada minuto, vê se há aviso para mandar.
import { lerSite, mandarAvisos } from './avisos.js';
import { atender, ehParada, refazer } from './conversa.js';
import { Guarda } from './guarda.js';
import { chaveDe, senhaDoTelegram, situacao } from './ligar.js';
import { pagina } from './pagina.js';
import { dentroDoHorario, HORA, MINUTO } from './regras.js';
import { falar } from './telegram.js';
import { naoDeu } from './textos.js';

const CABECALHOS = { 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' };

export default {
  async fetch(pedido, env) {
    const { pathname: caminho, hostname } = new URL(pedido.url);
    if (pedido.method === 'POST' && caminho === '/telegram') return receber(pedido, env);
    if (pedido.method !== 'GET' || !['/', '/estado'].includes(caminho)) return new Response('Não existe.', { status: 404, headers: CABECALHOS });
    // sem a porta nem o ponto final: senão qualquer visita com o endereço escrito de outro jeito religaria o robô
    const estado = await estadoAgora(env, `https://${hostname.replace(/\.$/, '')}`);
    if (caminho === '/estado') return Response.json(estado, { headers: CABECALHOS });
    return new Response(pagina(estado), { headers: { ...CABECALHOS, 'content-type': 'text/html; charset=utf-8' } });
  },

  async scheduled(evento, env) {
    const chave = chaveDe(env);
    if (!chave) return;
    const agora = evento.scheduledTime;
    const guarda = new Guarda(env.DB);
    await guarda.preparar();
    if (agora < ((await guarda.ler('tentar_depois_de')) ?? 0)) return;
    const { ligado } = await situacao({ env, guarda, site: env.SITE, agora });
    if (!ligado) return void (await guarda.gravar('tentar_depois_de', agora + 10 * MINUTO));

    if (naHoraDe(agora, 5 * MINUTO)) await lerSite({ guarda, site: env.SITE, agora });
    if (naHoraDe(agora, HORA)) await guarda.limparAntigos(agora);
    if (dentroDoHorario(agora) && (await mandarAvisos({ guarda, chave, agora })) === 'chave') {
      await guarda.gravar('ligado', { ...(await guarda.ler('ligado')), marca: '' }); // a chave foi trocada no BotFather
    }
  },
};

async function estadoAgora(env, endereco) {
  const guarda = new Guarda(env.DB);
  try {
    await guarda.preparar();
    return await situacao({ env, guarda, site: env.SITE, agora: Date.now(), endereco });
  } catch {
    return { ligado: false, motivo: 'banco-fora' };
  }
}

const naHoraDe = (agora, intervalo) => Math.floor(agora / MINUTO) % (intervalo / MINUTO) === 0;

/** Mensagem do Telegram. Sem a senha combinada, nada é lido. */
async function receber(pedido, env) {
  const chave = chaveDe(env);
  if (!chave || !iguais(pedido.headers.get('x-telegram-bot-api-secret-token') ?? '', await senhaDoTelegram(chave))) {
    return new Response('Não existe.', { status: 404, headers: CABECALHOS });
  }
  const update = await pedido.json().catch(() => null);
  if (!update) return new Response(null, { status: 200 });
  const fala = falar(chave);
  const guarda = new Guarda(env.DB);
  const atualizar = () => lerSite({ guarda, site: env.SITE, agora: Date.now(), limite: 3000 });
  try {
    await atender(update, { guarda, fala, site: env.SITE, atualizar });
  } catch {
    if (ehParada(update)) return new Response(null, { status: 500 }); // o Telegram manda de novo: parar não pode se perder
    const chat = update.message?.chat?.id ?? update.callback_query?.from?.id;
    if (chat) await fala.enviar(chat, naoDeu(refazer(update)));
  }
  return new Response(null, { status: 200 });
}

function iguais(a, b) {
  let diferenca = a.length ^ b.length;
  for (let i = 0; i < b.length; i++) diferenca |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diferenca === 0;
}
